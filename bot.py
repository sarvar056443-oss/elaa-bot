"""
ELAA 4.0 - Ultimate Stable Edition
Fixed by Tannoz: Solves 404 Model Errors & Callback Crashes
"""

import os
import re
import logging
import sqlite3
import io
import time
import datetime
import hashlib
import asyncio
import traceback
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Tuple, Optional, List
from functools import wraps

import fitz  # PyMuPDF
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from PIL import Image
import google.generativeai as genai
from duckduckgo_search import DDGS

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes
)
from telegram.constants import ChatAction

# ============== CONFIGURATION ==============

logging.basicConfig(
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# API KEYS
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
PORT = int(os.environ.get("PORT", 8080))
ADMIN_IDS = [int(id) for id in os.environ.get("ADMIN_IDS", "").split(",") if id]

# Configure Gemini
if not GOOGLE_API_KEY:
    logger.error("❌ GOOGLE_API_KEY topilmadi! Render Environment Variablesni tekshiring.")
else:
    genai.configure(api_key=GOOGLE_API_KEY)

# AVAILABLE MODELS - FAQAT ESKI VA ISHONCHLI MODEL
AVAILABLE_MODELS = [
    'gemini-pro',       # V1.0 Barqaror
    'models/gemini-pro' # Alternativ nom
]

def get_working_model():
    """Find a working Gemini model"""
    for model_name in AVAILABLE_MODELS:
        try:
            logger.info(f"🧪 Testing model: {model_name}...")
            test_model = genai.GenerativeModel(model_name)
            response = test_model.generate_content("Hi")
            if response:
                logger.info(f"✅ Working model found: {model_name}")
                return model_name, test_model
        except Exception as e:
            logger.warning(f"❌ Model {model_name} failed: {e}")
            continue
    
    logger.error("No working model found, forcing default 'gemini-pro'")
    return "gemini-pro", genai.GenerativeModel("gemini-pro")

MODEL_NAME, model = get_working_model()

# Patterns
URL_PATTERN = re.compile(r'https?://[^\s<>"{}|\\^`\[\]]+')
SEARCH_TRIGGERS = ["qidir", "topib ber", "search", "google", "info", "haqida", "yangilik", "news", "kim", "nima", "izla"]

# Rate limiting
user_last_request = {}
RATE_LIMIT_SECONDS = 2

# ============== DATABASE & CACHING ==============

DB_PATH = "elaa_final_v5.db" # Yangi toza baza

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            context_text TEXT,
            learning_mode TEXT,
            last_interaction TIMESTAMP,
            message_count INTEGER DEFAULT 0,
            first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Conversation history
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversation_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            role TEXT,
            content TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')
    
    # Smart Cache Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS smart_cache (
            query_hash TEXT PRIMARY KEY,
            response TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    logger.info("Database initialized.")

def get_cached_response(query: str) -> Optional[str]:
    try:
        query_hash = hashlib.md5(query.strip().lower().encode()).hexdigest()
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT response FROM smart_cache WHERE query_hash = ?", (query_hash,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    except: return None

def save_to_cache(query: str, response: str):
    try:
        query_hash = hashlib.md5(query.strip().lower().encode()).hexdigest()
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO smart_cache (query_hash, response) VALUES (?, ?)", 
                      (query_hash, response))
        conn.commit()
        conn.close()
    except: pass

def get_user_context(user_id: int) -> Tuple[str, str]:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT context_text, learning_mode FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    conn.close()
    return (result[0] or "", result[1] or "normal") if result else ("", "normal")

def update_user_context(user_id: int, context_text: str = None, mode: str = None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
    
    now = datetime.datetime.now()
    if cursor.fetchone():
        if context_text is not None:
            cursor.execute("UPDATE users SET context_text = ?, last_interaction = ? WHERE user_id = ?", 
                          (context_text, now, user_id))
        if mode is not None:
            cursor.execute("UPDATE users SET learning_mode = ?, last_interaction = ? WHERE user_id = ?", 
                          (mode, now, user_id))
        cursor.execute("UPDATE users SET message_count = message_count + 1 WHERE user_id = ?", (user_id,))
    else:
        cursor.execute("""INSERT INTO users (user_id, context_text, learning_mode, last_interaction, message_count) 
                          VALUES (?, ?, ?, ?, 1)""",
                      (user_id, context_text or "", mode or "normal", now))
    conn.commit()
    conn.close()

def add_conversation_message(user_id: int, role: str, content: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""INSERT INTO conversation_history (user_id, role, content) VALUES (?, ?, ?)""",
                  (user_id, role, content[:4000]))
    
    cursor.execute("""
        DELETE FROM conversation_history 
        WHERE user_id = ? AND id NOT IN (
            SELECT id FROM conversation_history 
            WHERE user_id = ? 
            ORDER BY timestamp DESC 
            LIMIT 20
        )
    """, (user_id, user_id))
    conn.commit()
    conn.close()

def get_conversation_history(user_id: int, limit: int = 10) -> List[dict]:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT role, content FROM conversation_history 
        WHERE user_id = ? 
        ORDER BY timestamp DESC 
        LIMIT ?
    """, (user_id, limit))
    results = cursor.fetchall()
    conn.close()
    return [{"role": r[0], "content": r[1]} for r in reversed(results)]

def get_bot_stats() -> dict:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    cursor.execute("SELECT SUM(message_count) FROM users")
    total_messages = cursor.fetchone()[0] or 0
    conn.close()
    return {
        "total_users": total_users,
        "total_messages": total_messages,
        "model": MODEL_NAME
    }

# ============== SYSTEM PROMPT ==============

SYSTEM_PROMPT = """
🧠 Siz ELAA 4.0 - Professional AI Mentor.
Yaratuvchi: Aziz (Elite Developer).

MAQSAD: Aniq va lo'nda javob berish.

WEB QIDIRUV NATIJALARI:
{search_results}

KONTEKST:
{context}

SUHBAT TARIXI:
{history}

SAVOL: {question}
"""

# ============== RETRY DECORATOR ==============

def retry_with_backoff(max_retries: int = 3, base_delay: float = 1.0):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        await asyncio.sleep(base_delay * (2 ** attempt))
            raise last_exception
        return wrapper
    return decorator

# ============== WEB SEARCH ==============

def perform_web_search(query: str, max_results: int = 3) -> str:
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        if not results: return "Topilmadi."
        
        text = "🔍 QIDIRUV:\n"
        for i, r in enumerate(results, 1):
            text += f"\n{i}. {r.get('title')}\n{r.get('body')[:200]}...\n"
        return text
    except Exception as e:
        logger.error(f"Search error: {e}")
        return ""

def should_search(text: str) -> bool:
    return any(trigger in text.lower() for trigger in SEARCH_TRIGGERS)

# ============== PDF & URL TOOLS ==============

def fetch_url(url: str, max_chars: int = 10000) -> str:
    try:
        ua = UserAgent()
        response = requests.get(url, headers={'User-Agent': ua.random}, timeout=10, verify=False)
        soup = BeautifulSoup(response.content, 'lxml')
        for tag in soup(['script', 'style']): tag.decompose()
        text = soup.get_text(separator='\n', strip=True)
        return re.sub(r'\n{3,}', '\n\n', text)[:max_chars]
    except Exception as e:
        return f"URL Xatosi: {e}"

def extract_pdf(pdf_bytes: bytes, max_pages: int = 50) -> str:
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        texts = []
        for i in range(min(len(doc), max_pages)):
            page = doc[i]
            text = page.get_text()
            if text.strip():
                clean_text = re.sub(r'\s+', ' ', text)
                texts.append(f"[Sahifa {i+1}] {clean_text}")
        doc.close()
        return "\n\n".join(texts)[:30000]
    except Exception as e:
        return ""

# ============== SAFE REPLY (FIXED) ==============

async def safe_reply(update: Update, text: str, reply_markup=None):
    """Crash-proof message sending - Fixed for CallbackQuery"""
    try:
        # Xabar kimdan kelganini aniqlaymiz (Message yoki CallbackQuery)
        target_message = update.message or (update.callback_query.message if update.callback_query else None)
        
        if not target_message:
            logger.error("❌ Reply target not found!")
            return

        clean = text.replace('**', '*').replace('__', '_')
        if len(clean) > 4000:
            chunks = [clean[i:i+4000] for i in range(0, len(clean), 4000)]
            for i, chunk in enumerate(chunks):
                markup = reply_markup if i == len(chunks) - 1 else None
                await target_message.reply_text(chunk, reply_markup=markup)
        else:
            await target_message.reply_text(clean, reply_markup=reply_markup)
    except Exception as e:
        logger.error(f"Reply error: {e}")

# ============== KEYBOARDS ==============

def get_main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📚 Dars", callback_data="cmd_start"), InlineKeyboardButton("📝 Vazifa", callback_data="cmd_task")],
        [InlineKeyboardButton("🎓 Imtihon", callback_data="cmd_exam"), InlineKeyboardButton("🌍 Tahlil", callback_data="cmd_analyze")],
        [InlineKeyboardButton("📊 Info", callback_data="cmd_status"), InlineKeyboardButton("🗑️ Tozalash", callback_data="cmd_clear")]
    ])

def get_category_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🌍 Logistika", callback_data="cat_logistics")],
        [InlineKeyboardButton("♟️ Geopolitika", callback_data="cat_geopolitics")],
        [InlineKeyboardButton("✈️ Aviatsiya", callback_data="cat_aviation")],
        [InlineKeyboardButton("⚛️ Matematika", callback_data="cat_mathematics")]
    ])

# ============== AI CORE ==============

@retry_with_backoff(max_retries=3)
async def ask_ai(question: str, user_id: int, search_results: str = "", image: Image.Image = None) -> str:
    # 1. Check Cache
    if not image and not search_results:
        cached = get_cached_response(question)
        if cached: return cached

    context_text, _ = get_user_context(user_id)
    history = get_conversation_history(user_id, limit=6)
    history_text = "\n".join([f"{'👤' if m['role']=='user' else '🤖'}: {m['content'][:200]}" for m in history])
    
    prompt = SYSTEM_PROMPT.format(
        search_results=search_results or "Yo'q",
        context=context_text[:3000] if context_text else "Yo'q",
        history=history_text,
        question=question
    )
    
    try:
        inputs = [prompt, image] if image else [prompt]
        response = model.generate_content(inputs)
        
        # Save history and cache
        add_conversation_message(user_id, "user", question)
        add_conversation_message(user_id, "assistant", response.text[:500])
        
        if not image and not search_results:
            save_to_cache(question, response.text)
            
        return response.text
    except Exception as e:
        logger.error(f"AI Error: {e}")
        return "⚠️ Tizimda nosozlik. Iltimos, keyinroq urinib ko'ring yoki /clear qiling."

# ============== HANDLERS ==============

def check_rate_limit(user_id: int) -> bool:
    now = time.time()
    last = user_last_request.get(user_id, 0)
    if now - last < RATE_LIMIT_SECONDS: return False
    user_last_request[user_id] = now
    return True

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    update_user_context(user.id, mode="normal")
    text = f"🚀 *ELAA 4.0: Ultimate*\n\nSalom *{user.first_name}*! Men tayyorman.\nQuyidagi menyudan foydalaning."
    await safe_reply(update, text, reply_markup=get_main_keyboard())

async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "💡 *YORDAM*\n\n/start - Bosh menyu\n/clear - Xotirani tozalash\n/search [so'z] - Google qidiruv"
    await safe_reply(update, text, reply_markup=get_main_keyboard())

async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    ctx, _ = get_user_context(user_id)
    stats = get_bot_stats()
    text = f"📊 *STATUS*\n\nSizning ID: `{user_id}`\nXotira: {len(ctx)} belgi\nBot: {stats['total_users']} foydalanuvchi"
    await safe_reply(update, text)

async def cmd_clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    update_user_context(update.effective_user.id, context_text="")
    await safe_reply(update, "🗑️ Miyya tozalandi!")

async def cmd_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = ' '.join(context.args)
    if not query: return await safe_reply(update, "❓ Nima qidiramiz? /search [so'z]")
    
    await context.bot.send_chat_action(update.effective_chat.id, ChatAction.TYPING)
    results = perform_web_search(query)
    resp = await ask_ai(f"Qidiruv natijalarini tahlil qil: {query}", update.effective_user.id, search_results=results)
    await safe_reply(update, resp)

async def cmd_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await safe_reply(update, await ask_ai("Mavzu bo'yicha qiyin amaliy vazifa ber.", update.effective_user.id))

async def cmd_exam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await safe_reply(update, await ask_ai("5 ta test savoli tuz (qiyin).", update.effective_user.id))

async def cmd_analyze(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await safe_reply(update, await ask_ai("Joriy geopolitik vaziyatni tahlil qil.", update.effective_user.id))

async def cmd_categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await safe_reply(update, "📚 Yo'nalishni tanlang:", reply_markup=get_category_keyboard())

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    
    if data == "cmd_start": await query.message.reply_text("Savol bering!")
    elif data == "cmd_task": await cmd_task(update, context)
    elif data == "cmd_exam": await cmd_exam(update, context)
    elif data == "cmd_analyze": await cmd_analyze(update, context)
    elif data == "cmd_status": await cmd_status(update, context)
    elif data == "cmd_clear": await cmd_clear(update, context)
    elif data.startswith("cat_"): await query.message.reply_text(f"✅ {data} tanlandi. Savol bering.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text
    if not text or not check_rate_limit(user.id): return
    
    await context.bot.send_chat_action(update.effective_chat.id, ChatAction.TYPING)
    
    urls = URL_PATTERN.findall(text)
    if urls:
        content = fetch_url(urls[0])
        ctx, _ = get_user_context(user.id)
        update_user_context(user.id, context_text=ctx + f"\n[URL]: {content[:3000]}")
        await update.message.reply_text("✅ Link o'qildi. Savol bering.")
        return

    search_res = perform_web_search(text) if should_search(text) else ""
    resp = await ask_ai(text, user.id, search_results=search_res)
    await safe_reply(update, resp)

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not check_rate_limit(update.effective_user.id): return
    photo = update.message.photo[-1]
    file = await context.bot.get_file(photo.file_id)
    img_bytes = await file.download_as_bytearray()
    
    caption = update.message.caption or "Rasmni tahlil qil."
    resp = await ask_ai(caption, update.effective_user.id, image=Image.open(io.BytesIO(img_bytes)))
    await safe_reply(update, resp)

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    doc = update.message.document
    if not doc.file_name.lower().endswith('.pdf'): return await update.message.reply_text("Faqat PDF!")
    
    file = await context.bot.get_file(doc.file_id)
    text = extract_pdf(bytes(await file.download_as_bytearray()))
    
    ctx, _ = get_user_context(update.effective_user.id)
    update_user_context(update.effective_user.id, context_text=ctx + "\n" + text)
    await update.message.reply_text(f"✅ Kitob o'qildi ({len(text)} belgi).")

# ============== HEALTH SERVER ==============

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.wfile.write(b'{"status":"ok"}')
    def log_message(self, format, *args): return

def run_health_server():
    server = HTTPServer(('0.0.0.0', PORT), HealthCheckHandler)
    server.serve_forever()

# ============== MAIN ==============

def main():
    init_db()
    threading.Thread(target=run_health_server, daemon=True).start()
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("clear", cmd_clear))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(CommandHandler("search", cmd_search))
    app.add_handler(CommandHandler("task", cmd_task))
    app.add_handler(CommandHandler("exam", cmd_exam))
    app.add_handler(CommandHandler("analyze", cmd_analyze))
    app.add_handler(CommandHandler("categories", cmd_categories))
    
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.Document.PDF, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print(f"🚀 ELAA 4.0 Started with {MODEL_NAME}")
    app.run_polling()

if __name__ == "__main__":
    main()
