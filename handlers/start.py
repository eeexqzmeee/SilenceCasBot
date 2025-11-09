from telebot import TeleBot
from telebot.types import Message
from database import Database
from utils.keyboards import main_menu

db = Database()


def register_start_handler(bot: TeleBot):
    start_message = """🎮 *Добро пожаловать в SILENCE CASINO*

Профессиональная игровая платформа с прямыми выплатами через CryptoBot.

🎲 *Доступные игры:*
• **Кости** — классические азартные игры
• **Спортивные симуляторы** — дартс, боулинг, футбол, баскетбол
• **Игровые автоматы** — слоты с системой комбинаций

💎 *Преимущества:*
• Прямые выплаты через CryptoBot
• Прозрачные правила и коэффициенты
• Полная статистика игр
• Профессиональная поддержка

Выберите игру для начала:"""

    @bot.message_handler(commands=['start'])
    def start_handler(message: Message):
        user_id = message.from_user.id
        username = message.from_user.username or message.from_user.first_name
        db.create_user(user_id, username)

        bot.send_message(
            message.chat.id,
            start_message,
            parse_mode='Markdown',
            reply_markup=main_menu()
        )