import os
import shutil
import tempfile
import logging
from dotenv import load_dotenv

from telegram import Update, ReplyKeyboardRemove
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)

from file_parser import extract_text
from analyzer import analyze, format_result, generate_feedback_docx
from template_generator import generate_all_templates

# Load env variables
load_dotenv()

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
# set higher logging level for httpx to avoid all GET and POST requests being logged
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

WAITING_JD, WAITING_RESUME = range(2)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Send a message when the command /start is issued."""
    user = update.effective_user
    welcome_text = (
        f"Hi {user.first_name}! 👋\n\n"
        "I am the AI Resume Analyzer Bot.\n"
        "I will compare your resume against a Job Description and give you detailed feedback.\n\n"
        "Let's start! Please send me the *Job Description*.\n"
        "You can send it as a regular text message OR upload a PDF/DOCX file."
    )
    await update.message.reply_text(welcome_text, parse_mode="Markdown")
    
    # Initialize user data context
    context.user_data["temp_dir"] = tempfile.mkdtemp(prefix=f"resume_bot_{user.id}_")
    return WAITING_JD

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancels and ends the conversation."""
    await update.message.reply_text(
        "Conversation cancelled. Send /start to try again.", 
        reply_markup=ReplyKeyboardRemove()
    )
    cleanup_temp_dir(context)
    return ConversationHandler.END

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /help is issued."""
    help_text = (
        "How to use this bot:\n"
        "1. Send /start\n"
        "2. Provide the Job Description (text or file)\n"
        "3. Upload your Resume (PDF or DOCX)\n\n"
        "Commands:\n"
        "/start - Start the analysis process\n"
        "/cancel - Reset the current process\n"
        "/help - Show this help message"
    )
    await update.message.reply_text(help_text)

async def handle_jd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handles the Job Description input (text or file)."""
    if "temp_dir" not in context.user_data:
        context.user_data["temp_dir"] = tempfile.mkdtemp()
        
    temp_dir = context.user_data["temp_dir"]
    
    try:
        # Check if text
        if update.message.text:
            context.user_data['jd_text'] = update.message.text
            await update.message.reply_text("Job Description received! ✅\n\nNow, please upload your *Resume* as a PDF or DOCX file.", parse_mode="Markdown")
            return WAITING_RESUME
            
        # Check if document
        elif update.message.document:
            file = await update.message.document.get_file()
            file_name = update.message.document.file_name
            ext = os.path.splitext(file_name)[1].lower()
            
            if ext not in [".pdf", ".docx", ".txt"]:
                await update.message.reply_text("Unsupported file format. Please upload a PDF, DOCX, or TXT file for the Job Description, or send it as plain text.")
                return WAITING_JD
                
            file_path = os.path.join(temp_dir, f"jd_{file_name}")
            await file.download_to_drive(file_path)
            
            jd_text = extract_text(file_path)
            context.user_data['jd_text'] = jd_text
            
            await update.message.reply_text("Job Description file processed! ✅\n\nNow, please upload your *Resume* as a PDF or DOCX file.", parse_mode="Markdown")
            return WAITING_RESUME
            
        else:
             await update.message.reply_text("Please send the Job Description as text or upload a document.")
             return WAITING_JD
             
    except Exception as e:
        logger.error(f"Error processing JD: {e}")
        await update.message.reply_text(f"Sorry, I couldn't process the Job Description: {str(e)}\nPlease try again.")
        return WAITING_JD


async def handle_resume(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handles the Resume document and triggers analysis."""
    if not update.message.document:
        await update.message.reply_text("Please upload your Resume as a PDF or DOCX file.")
        return WAITING_RESUME
        
    temp_dir = context.user_data.get("temp_dir")
    if not temp_dir:
        context.user_data["temp_dir"] = tempfile.mkdtemp()
        temp_dir = context.user_data["temp_dir"]
        
    try:
        file = await update.message.document.get_file()
        file_name = update.message.document.file_name
        ext = os.path.splitext(file_name)[1].lower()
        
        if ext not in [".pdf", ".docx"]:
            await update.message.reply_text("Please upload your Resume strictly as a PDF or DOCX document.")
            return WAITING_RESUME
            
        processing_msg = await update.message.reply_text("📄 Resume received! Extracting text...")
        
        file_path = os.path.join(temp_dir, f"resume_{file_name}")
        await file.download_to_drive(file_path)
        
        resume_text = extract_text(file_path)
        jd_text = context.user_data.get('jd_text', '')
        
        await processing_msg.edit_text("⚙️ Analyzing your resume with AI... This might take a few seconds.")
        
        analysis = await analyze(resume_text, jd_text)
        
        score = analysis.get("score", 0)
        formatted_result = format_result(analysis)
        
        # We use legacy Markdown rendering
        await update.message.reply_text(formatted_result, parse_mode="Markdown")
        
        # Generate and send the feedback as a downloadable DOCX
        feedback_path = os.path.join(temp_dir, "ATS_Feedback_Report.docx")
        generate_feedback_docx(analysis, feedback_path)
        with open(feedback_path, "rb") as f:
            await update.message.reply_document(
                document=f,
                caption="📥 Download your detailed feedback report as a document here!",
            )
        
        if score < 75:
            await update.message.reply_text(
                "Your score is below 75. Don't worry, 🤖 I've generated 3 resume templates for you "
                "that are optimized for modern Applicant Tracking Systems. Downloading..."
            )
            templates_dir = os.path.join(temp_dir, "templates_out")
            template_files = generate_all_templates(templates_dir)
            
            template_descriptions = {
                "Modern_Template.docx": "🎨 *Modern Template*\nClean two-column style with blue accents. Best for tech, creative, and modern corporate roles.",
                "Minimal_Template.docx": "📝 *Minimal Template*\nSingle column, lots of whitespace, serif font. Clean and highly ATS-readable.",
                "Executive_Template.docx": "👔 *Executive Template*\nFormal, bold headers, traditional layout. Best for senior, management, and traditional roles."
            }
            
            for t_path in template_files:
                filename = os.path.basename(t_path)
                desc = template_descriptions.get(filename, "Resume Template")
                with open(t_path, "rb") as f:
                    await update.message.reply_document(
                        document=f,
                        caption=desc,
                        parse_mode="Markdown"
                    )
                    
        await update.message.reply_text("Analysis complete! Send /start to analyze another resume.")
        
    except Exception as e:
        logger.error(f"Error processing Resume or Analysis: {e}")
        await update.message.reply_text(f"An error occurred during processing: {str(e)}\nPlease try again with /start")
        
    finally:
        cleanup_temp_dir(context)
        
    return ConversationHandler.END

def cleanup_temp_dir(context: ContextTypes.DEFAULT_TYPE):
    """Helper to delete temporary directory."""
    temp_dir = context.user_data.get("temp_dir")
    if temp_dir and os.path.exists(temp_dir):
        try:
            shutil.rmtree(temp_dir)
            logger.info(f"Cleaned up temp dir: {temp_dir}")
        except Exception as e:
            logger.error(f"Failed to cleanup temp dir {temp_dir}: {e}")
        context.user_data.pop("temp_dir", None)

def main() -> None:
    """Run the bot."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token or token == "your_telegram_bot_token_here":
        logger.error("Please set TELEGRAM_BOT_TOKEN in .env")
        return

    application = (
        Application.builder()
        .token(token)
        .connect_timeout(30)
        .read_timeout(30)
        .write_timeout(30)
        .build()
    )

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            WAITING_JD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_jd),
                MessageHandler(filters.Document.ALL, handle_jd),
            ],
            WAITING_RESUME: [
                MessageHandler(filters.Document.ALL, handle_resume),
            ]
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    application.add_handler(conv_handler)
    application.add_handler(CommandHandler("help", help_command))

    logger.info("Starting bot...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
