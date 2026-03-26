import os
import json
import logging
from openai import AsyncOpenAI

logger = logging.getLogger(__name__)

async def analyze(resume_text: str, jd_text: str) -> dict:
    """
    Calls OpenRouter API to analyze the resume against the job description.
    """
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is not set in the environment.")
        
    # Using Groq's fast OpenAI-compatible endpoint
    client = AsyncOpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=api_key,
    )
    
    # Extremely concise prompt to minimize input tokens
    prompt = f"""
    Analyze this Resume against the Job Description. Return ONLY valid JSON.
    Schema: {{"score": <target int 0-100>, "verdict": "<short verdict>", "strengths": ["<s1>", "<s2>"], "gaps": ["<g1>", "<g2>"], "improvements": ["<i1>", "<i2>"], "keywords_missing": ["<k1>", "<k2>"], "ats_tips": ["<t1>", "<t2>"]}}
    
    JD: {jd_text}
    
    Resume: {resume_text}
    """
    
    try:
        response = await client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=600, # Limit output tokens severely to save cost
            temperature=0.1
        )
        
        # Parse JSON safely
        result_text = response.choices[0].message.content.strip()
        
        # Remove potential markdown JSON block formatting if Claude includes it
        if result_text.startswith("```json"):
            result_text = result_text[7:]
        elif result_text.startswith("```"):
            result_text = result_text[3:]
            
        if result_text.endswith("```"):
            result_text = result_text[:-3]
            
        result_text = result_text.strip()
        
        data = json.loads(result_text)
        return dict(data)
        
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON from AI. Raw output: {result_text}")
        raise ValueError("Failed to parse analysis result from the AI. Please try again.")
    except Exception as e:
        logger.error(f"Error calling OpenRouter API: {e}")
        raise ValueError(f"Analysis failed: {e}")

def format_result(analysis: dict) -> str:
    """
    Formats the JSON dictionary into a Telegram-friendly MarkdownV2 string.
    Note: Telegram MarkdownV2 requires escaping certain characters, but since
    we will use `parse_mode='Markdown'` (legacy but widely used for simplicity) 
    or HTML, let's just make it generic markdown style and let the bot send it without parse_mode or with Markdown, 
    but actually we must format it carefully for telegram.
    We will use Markdown parsing in the bot.
    """
    score = analysis.get("score", 0)
    verdict = analysis.get("verdict", "")
    
    def format_list(items):
        return "\n".join([f"• {item}" for item in items]) if items else "• None"
        
    strengths = format_list(analysis.get("strengths", []))
    gaps = format_list(analysis.get("gaps", []))
    improvements = format_list(analysis.get("improvements", []))
    keywords = ", ".join(analysis.get("keywords_missing", [])) if analysis.get("keywords_missing") else "None"
    tips = format_list(analysis.get("ats_tips", []))
    
    score_emoji = "🟢" if score >= 75 else ("🟡" if score >= 50 else "🔴")
    
    formatted = f"""
{score_emoji} *ATS Match Score:* {score}/100
_{verdict}_

💪 *Key Strengths:*
{strengths}

⚠️ *Identified Gaps:*
{gaps}

🛠️ *Recommended Improvements:*
{improvements}

🔑 *Missing Keywords:*
{keywords}

🤖 *ATS Optimization Tips:*
{tips}
"""
    return formatted.strip()

import docx
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def generate_feedback_docx(analysis: dict, filepath: str):
    """
    Generates a DOCX file containing the comprehensive analysis feedback.
    """
    doc = docx.Document()
    
    title = doc.add_heading("Resume ATS Analysis Feedback", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    score = analysis.get("score", 0)
    verdict = analysis.get("verdict", "")
    
    score_heading = doc.add_heading(f"ATS Match Score: {score}/100", level=1)
    
    doc.add_paragraph(verdict).runs[0].italic = True
    
    def add_section(section_title, items):
        doc.add_heading(section_title, level=2)
        if items:
            for item in items:
                doc.add_paragraph(item, style='List Bullet')
        else:
            doc.add_paragraph("None identified.")
            
    add_section("Key Strengths", analysis.get("strengths", []))
    add_section("Identified Gaps", analysis.get("gaps", []))
    add_section("Recommended Improvements", analysis.get("improvements", []))
    
    keywords = analysis.get("keywords_missing", [])
    doc.add_heading("Missing Keywords", level=2)
    if keywords:
        doc.add_paragraph(", ".join(keywords))
    else:
        doc.add_paragraph("None identified.")
        
    add_section("ATS Optimization Tips", analysis.get("ats_tips", []))
    
    doc.save(filepath)
