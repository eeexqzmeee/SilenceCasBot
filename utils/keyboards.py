from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("🎲 Кости", callback_data='dice_btn'),
        InlineKeyboardButton("🎯 Дартс", callback_data='darts_btn'),
        InlineKeyboardButton("🎰 Слоты", callback_data='slots_btn')
    )
    markup.row(
        InlineKeyboardButton("🎳 Боулинг", callback_data='bowling_btn'),
        InlineKeyboardButton("⚽️ Футбол", callback_data='football_btn'),
        InlineKeyboardButton("🏀 Баскетбол", callback_data='basketball_btn')
    )
    markup.row(InlineKeyboardButton("👤 Профиль", callback_data='profile_btn'))
    return markup

def profile_menu():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("📋 История", callback_data='history_btn'))
    markup.row(InlineKeyboardButton("⬅️ Назад", callback_data='back_to_main'))
    return markup

def history_menu():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("⬅️ Назад", callback_data='profile_btn'))
    return markup

def crypto_currency_menu(back_to='back_to_main'):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("💎 USDT", callback_data='currency_usdt'),
        InlineKeyboardButton("₿ Bitcoin", callback_data='currency_btc'),
        InlineKeyboardButton("🔷 Ethereum", callback_data='currency_eth'),
        InlineKeyboardButton("⚡ TON", callback_data='currency_ton')
    )
    markup.row(InlineKeyboardButton("⬅️ Назад", callback_data=back_to))
    return markup

def dice_menu():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("Чет/Нечет", callback_data='dice_even_odd'))
    markup.row(InlineKeyboardButton("Угадай число", callback_data='dice_guess'))
    markup.row(InlineKeyboardButton("⬅️ Назад", callback_data='back_to_main'))
    return markup

def dice_even_odd_menu():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("Чет", callback_data='dice_even'))
    markup.row(InlineKeyboardButton("Нечет", callback_data='dice_odd'))
    markup.row(InlineKeyboardButton("⬅️ Назад", callback_data='dice_btn'))
    return markup

def dice_guess_menu():
    markup = InlineKeyboardMarkup(row_width=3)
    buttons = [InlineKeyboardButton(str(i), callback_data=f'dice_number_{i}') for i in range(1, 7)]
    markup.add(*buttons)
    markup.row(InlineKeyboardButton("⬅️ Назад", callback_data='dice_btn'))
    return markup