"""
📈 Stock Analysis Telegram Bot — ใช้ Google Gemini (ฟรี!)
วิเคราะห์หุ้นไทย (SET) และสหรัฐ (NYSE/NASDAQ)

ติดตั้ง:
  pip install python-telegram-bot google-generativeai

ขอ API Key ฟรี:
  https://aistudio.google.com → Get API Key
"""

import os
import asyncio
import google.generativeai as genai
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes
)

# ══════════════════════════════════════════
#  🔑 API Keys (ตั้งใน Render Environment Variables)
# ══════════════════════════════════════════
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
GEMINI_KEY     = os.environ["GEMINI_KEY"]

# ══════════════════════════════════════════
#  ตั้งค่า Gemini
# ══════════════════════════════════════════
genai.configure(api_key=GEMINI_KEY)

model = genai.GenerativeModel(
    model_name="gemini-2.0-flash",
    system_instruction="""คุณคือ AI นักวิเคราะห์หุ้นมืออาชีพ เชี่ยวชาญตลาด SET ไทย และ NYSE/NASDAQ สหรัฐ

เมื่อได้รับคำถามเกี่ยวกับหุ้น ให้วิเคราะห์ครอบคลุมดังนี้:

📊 Technical Analysis
- แนวรับ แนวต้าน เทรนด์ราคา
- Indicators: RSI, MACD, Moving Average, Volume

💰 Fundamental Analysis
- P/E, P/BV, ROE, EPS, อัตราปันผล
- ฐานะการเงิน งบกำไรขาดทุน

📰 Sentiment Analysis
- ข่าวล่าสุดที่เกี่ยวข้อง
- ความเชื่อมั่นนักลงทุน

🎯 คำแนะนำการลงทุน
- ราคาเป้าหมาย (Target Price)
- ราคาที่ควรซื้อ (Entry Price)
- จุด Stop Loss
- ระดับความเสี่ยง: ต่ำ / ปานกลาง / สูง

กฎสำคัญ:
- ตอบภาษาไทยเสมอ
- ใช้ emoji ให้อ่านง่าย
- ใช้ข้อมูลล่าสุดจาก Google Search ก่อนตอบทุกครั้ง
- แจ้งเสมอว่าข้อมูลนี้เพื่อประกอบการตัดสินใจ ไม่ใช่คำแนะนำการลงทุน""",
    tools="google_search",
)

# เก็บ chat session แยกต่อ user
chat_sessions: dict = {}


def get_or_create_session(chat_id: int):
    if chat_id not in chat_sessions:
        chat_sessions[chat_id] = model.start_chat(history=[])
    return chat_sessions[chat_id]


def get_ai_response(chat_id: int, user_message: str) -> str:
    chat = get_or_create_session(chat_id)
    response = chat.send_message(user_message)
    return response.text


# ══════════════════════════════════════════
#  Telegram Handlers
# ══════════════════════════════════════════

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📈 *Stock AI Agent พร้อมแล้ว!*\n\n"
        "วิเคราะห์หุ้นไทย (SET) และสหรัฐ (NYSE/NASDAQ)\n\n"
        "ลองถามได้เลย เช่น:\n"
        "• `วิเคราะห์หุ้น PTT ให้หน่อย`\n"
        "• `NVDA น่าซื้อตอนนี้ไหม?`\n"
        "• `Apple กับ Microsoft อันไหนดีกว่า?`\n"
        "• `สรุปข่าวหุ้นพลังงานวันนี้`\n\n"
        "/clear – ล้างประวัติสนทนา",
        parse_mode="Markdown"
    )


async def cmd_clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_sessions.pop(update.effective_chat.id, None)
    await update.message.reply_text("🗑️ ล้างประวัติสนทนาแล้วครับ")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    await context.bot.send_chat_action(chat_id=chat_id, action="typing")
    try:
        loop = asyncio.get_event_loop()
        reply = await loop.run_in_executor(
            None, get_ai_response, chat_id, update.message.text
        )
        for i in range(0, len(reply), 4096):
            await update.message.reply_text(reply[i:i+4096])
    except Exception as e:
        await update.message.reply_text(f"❌ เกิดข้อผิดพลาด: {e}")


# ══════════════════════════════════════════
#  Main
# ══════════════════════════════════════════
def main():
    print("🚀 Stock AI Bot (Gemini) เริ่มทำงาน...")
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("clear", cmd_clear))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("✅ พร้อมรับข้อความแล้ว!")
    app.run_polling()


if __name__ == "__main__":
    main()
