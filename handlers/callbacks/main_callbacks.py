from telebot import TeleBot
from telebot.types import CallbackQuery
from database import Database
from utils.keyboards import main_menu, profile_menu, history_menu

db = Database()


def register_main_callbacks(bot: TeleBot):
    @bot.callback_query_handler(func=lambda call: call.data == 'profile_btn')
    def profile_callback(call: CallbackQuery):
        user_id = call.from_user.id
        stats = db.get_user_stats(user_id)

        if stats:
            win_rate = (stats['games_won'] / stats['games_played'] * 100) if stats['games_played'] > 0 else 0

            profile_text = f"""👤 *Профиль игрока*

📊 *Статистика игр:*
├ 🎮 Сыграно игр: {stats['games_played']}
├ ✅ Побед: {stats['games_won']}
├ ❌ Поражений: {stats['games_lost']}
└ 📈 Процент побед: {win_rate:.1f}%"""
        else:
            profile_text = "❌ *Информация о профиле недоступна*\n\nДля создания статистики начните играть."

        bot.edit_message_text(
            profile_text,
            call.message.chat.id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=profile_menu()
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda call: call.data == 'history_btn')
    def history_callback(call: CallbackQuery):
        user_id = call.from_user.id
        games = db.get_game_history(user_id, 10)

        if games:
            history_text = "📋 *История игр*\n\n"
            for game in games:
                bet_amount, win_amount, game_type, currency, created_at = game
                emoji = "🟢" if win_amount > 0 else "🔴"
                result = f"+{win_amount}" if win_amount > 0 else f"-{bet_amount}"
                date = created_at.split()[0] if isinstance(created_at, str) else created_at

                history_text += f"{emoji} *{game_type}* | {currency}\n"
                history_text += f"   💰 {result}$ | {date}\n\n"
        else:
            history_text = "📋 *История игр*\n\nИстория игр отсутствует.\n\nНачните играть, чтобы увидеть историю."

        bot.edit_message_text(
            history_text,
            call.message.chat.id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=history_menu()
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda call: call.data == 'back_to_main')
    def back_to_main_callback(call: CallbackQuery):
        start_message = """🎮 *Игровая платформа SILENCE CASINO*

Добро пожаловать в профессиональную игровую систему!

🎲 *Доступные игры:*
• **Кости** — классические азартные игры
• **Спортивные симуляторы** — дартс, боулинг, футбол, баскетбол  
• **Игровые автоматы** — классические слоты

Выберите игру для начала:"""

        bot.edit_message_text(
            start_message,
            call.message.chat.id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=main_menu()
        )
        bot.answer_callback_query(call.id)