import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
import ollama
import os
import sys

def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        print(f'Не задана переменная окружения: {name}', file=sys.stderr)
        sys.exit(1)
    return value

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)


TOKEN = require_env('TELEGRAM_BOT_TOKEN')
MODEL_NAME = 'qwen2.5:3b' 

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=update.effective_chat.id, 
        text="Привет! Я бот, подключенный к локальной модели Ollama. Напиши мне что-нибудь!"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    
    try:
        # Отправляем запрос к Ollama
        response = ollama.chat(model=MODEL_NAME, messages=[
            {'role': 'user', 'content': user_text},
        ])
        
        bot_reply = response['message']['content']
        
        await context.bot.send_message(
            chat_id=update.effective_chat.id, 
            text=bot_reply
        )
    except Exception as e:
        logging.error(f"Ошибка при работе с Ollama: {e}")
        await context.bot.send_message(
            chat_id=update.effective_chat.id, 
            text="Извините, возникла ошибка при обращении к ИИ модели."
        )

if __name__ == '__main__':
    application = ApplicationBuilder().token(TOKEN).build()
    
    start_handler = CommandHandler('start', start)
    message_handler = MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message)
    
    application.add_handler(start_handler)
    application.add_handler(message_handler)
    
    print("Бот запущен...")
    application.run_polling()
