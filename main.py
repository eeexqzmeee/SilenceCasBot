from telebot import TeleBot
from config import Config
from handlers.start import register_start_handler
from handlers.callbacks.main_callbacks import register_main_callbacks
from handlers.callbacks.games import register_games_callbacks
from database import Database
import os

db = Database()
BOT_TOKEN = os.getenv('BOT_TOKEN')
bot = TeleBot(BOT_TOKEN)

register_start_handler(bot)
register_main_callbacks(bot)
register_games_callbacks(bot)

def main():
    try:
        print('🎰 Бот Silence Casino запущен!')
        bot.infinity_polling()
    except Exception as e:
        print(f'❌ Ошибка: {e}')
    finally:
        if hasattr(db, 'conn'):
            db.conn.close()
        print('🔚 Бот остановлен')

if __name__ == '__main__':
    main()