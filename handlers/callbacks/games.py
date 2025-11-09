from telebot import TeleBot
from telebot.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton
from database import Database
from crypto_bot import crypto_bot
from utils.keyboards import main_menu, dice_menu, dice_even_odd_menu, dice_guess_menu, crypto_currency_menu
from config import Config
import time

db = Database()
user_game_states = {}
user_bets = {}


def register_games_callbacks(bot: TeleBot):
    def send_game_to_channel(bot, user, game_type, bet_amount, currency, choice_text=None):
        username = user['username'] if user else "Неизвестный"

        game_names = {
            'dice_even_odd': "🎲 Чет/Нечет",
            'dice_guess': "🎲 Угадай число",
            'darts': "🎯 Дартс",
            'bowling': "🎳 Боулинг",
            'football': "⚽️ Футбол",
            'basketball': "🏀 Баскетбол",
            'slots': "🎰 Слоты"
        }

        game_name = game_names.get(game_type, "🎮 Игра")
        game_info = f"{game_name}\n👤 Игрок: @{username}\n💰 Ставка: {bet_amount}$ {currency}"

        if choice_text:
            game_info += f"\n🎯 Выбор: {choice_text}"

        keyboard = InlineKeyboardMarkup()
        keyboard.add(InlineKeyboardButton("🎯 Сделать ставку", url="https://t.me/silencecasinobot"))

        return bot.send_message(Config.CHANNEL_ID, game_info, reply_markup=keyboard)

    def process_game_result(bot, user_id, game_type, bet_amount, currency, is_win, multiplier=1):
        win_amount = bet_amount * multiplier if is_win else 0

        if is_win and win_amount > 0:
            transfer_result = crypto_bot.transfer(user_id, win_amount, currency)
            if transfer_result and transfer_result.get('ok'):
                result_text = f"💰 Выигрыш {win_amount}$ {currency} отправлен!"
            else:
                result_text = f"💰 Выигрыш {win_amount}$ {currency} (обратитесь в поддержку)"
        else:
            result_text = f"💸 Ставка {bet_amount}$ {currency} не сыграла"

        db.record_game(user_id, bet_amount, win_amount, game_type, currency)
        return result_text

    @bot.callback_query_handler(func=lambda call: call.data == 'dice_btn')
    def dice_game_menu(call: CallbackQuery):
        bot.edit_message_text(
            "🎲 *Игры в кости*\n\nВыберите тип игры:",
            call.message.chat.id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=dice_menu()
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda call: call.data in ['dice_even_odd', 'dice_guess'])
    def dice_game_type(call: CallbackQuery):
        user_id = call.from_user.id
        game_type = call.data

        user_game_states[user_id] = {'game': game_type, 'stage': 'waiting_currency'}

        if game_type == 'dice_even_odd':
            text = "🎲 *Чет/Нечет*\n\nКоэффициент: x1.9\nВероятность: 50%"
        else:
            text = "🎲 *Угадай число*\n\nКоэффициент: x5.8\nВероятность: 16.7%"

        bot.edit_message_text(
            f"{text}\n\nВыберите валюту:",
            call.message.chat.id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=crypto_currency_menu('dice_btn')
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda call: call.data.startswith('currency_'))
    def process_currency_selection(call: CallbackQuery):
        user_id = call.from_user.id
        currency = call.data.replace('currency_', '').upper()

        if user_id in user_game_states:
            user_game_states[user_id]['currency'] = currency
            user_game_states[user_id]['stage'] = 'waiting_amount'

            bot.edit_message_text(
                f"💎 Валюта: {currency}\n\nВведите сумму ставки в долларах:",
                call.message.chat.id,
                call.message.message_id,
                parse_mode='Markdown'
            )
        bot.answer_callback_query(call.id)

    @bot.message_handler(
        func=lambda message: message.from_user.id in user_game_states and user_game_states[message.from_user.id][
            'stage'] == 'waiting_amount')
    def process_bet_amount(message: Message):
        user_id = message.from_user.id
        game_state = user_game_states[user_id]

        try:
            bet_amount = float(message.text)

            if bet_amount < 1:
                bot.send_message(message.chat.id, "❌ Минимальная ставка: 1$")
                return

            currency = game_state['currency']
            invoice_result = crypto_bot.create_invoice(bet_amount, currency)

            if invoice_result and invoice_result.get('ok'):
                invoice = invoice_result.get('result')
                pay_url = invoice.get('pay_url')

                user_bets[user_id] = {
                    'amount': bet_amount,
                    'currency': currency,
                    'game_type': game_state['game']
                }

                if game_state['game'] in ['dice_even_odd', 'dice_guess']:
                    game_state['stage'] = 'waiting_choice'

                    keyboard = dice_even_odd_menu() if game_state['game'] == 'dice_even_odd' else dice_guess_menu()

                    bot.send_message(
                        message.chat.id,
                        f"💳 *Оплатите счет:* {bet_amount}$ {currency}\n\n[💳 Оплатить]({pay_url})\n\nПосле оплаты сделайте выбор:",
                        parse_mode='Markdown',
                        reply_markup=keyboard
                    )
                else:
                    bot.send_message(message.chat.id, f"💳 Оплатите [счет]({pay_url}) для начала игры",
                                     parse_mode='Markdown')

            else:
                bot.send_message(message.chat.id, "❌ Ошибка создания счета")

        except ValueError:
            bot.send_message(message.chat.id, "❌ Введите число")

    @bot.callback_query_handler(func=lambda call: call.data in ['dice_even', 'dice_odd'])
    def dice_even_odd_game(call: CallbackQuery):
        user_id = call.from_user.id

        if user_id not in user_bets:
            bot.answer_callback_query(call.id, "❌ Сначала оплатите ставку")
            return

        bet = user_bets[user_id]
        user_choice = call.data
        user = db.get_user_stats(user_id)

        bot.send_message(call.message.chat.id, "🎮 Игра началась! Следите за результатом в канале")

        send_game_to_channel(bot, user, 'dice_even_odd', bet['amount'], bet['currency'],
                             'чет' if user_choice == 'dice_even' else 'нечет')

        msg = bot.send_dice(Config.CHANNEL_ID, emoji='🎲')
        time.sleep(3.5)

        dice_value = msg.dice.value
        is_even = dice_value % 2 == 0
        is_win = (user_choice == 'dice_even' and is_even) or (user_choice == 'dice_odd' and not is_even)

        result_text = process_game_result(bot, user_id, 'dice_even_odd', bet['amount'], bet['currency'], is_win, 1.9)

        bot.send_message(Config.CHANNEL_ID, f"🎲 Выпало: {dice_value} ({'чет' if is_even else 'нечет'})\n{result_text}")
        bot.send_message(call.message.chat.id, result_text, reply_markup=main_menu())

        del user_bets[user_id]
        del user_game_states[user_id]
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda call: call.data.startswith('dice_number_'))
    def dice_guess_game(call: CallbackQuery):
        user_id = call.from_user.id

        if user_id not in user_bets:
            bot.answer_callback_query(call.id, "❌ Сначала оплатите ставку")
            return

        bet = user_bets[user_id]
        user_choice = int(call.data.split('_')[2])
        user = db.get_user_stats(user_id)

        bot.send_message(call.message.chat.id, "🎮 Игра началась! Следите за результатом в канале")

        send_game_to_channel(bot, user, 'dice_guess', bet['amount'], bet['currency'], str(user_choice))

        msg = bot.send_dice(Config.CHANNEL_ID, emoji='🎲')
        time.sleep(3.5)

        dice_value = msg.dice.value
        is_win = user_choice == dice_value

        result_text = process_game_result(bot, user_id, 'dice_guess', bet['amount'], bet['currency'], is_win, 5.8)

        bot.send_message(Config.CHANNEL_ID, f"🎲 Выпало: {dice_value}\n{result_text}")
        bot.send_message(call.message.chat.id, result_text, reply_markup=main_menu())

        del user_bets[user_id]
        del user_game_states[user_id]
        bot.answer_callback_query(call.id)

    # Остальные игры
    game_handlers = {
        'darts': {'text': "🎯 *Дартс*\n\nКоэффициент: x3.8", 'emoji': '🎯', 'win_cond': lambda x: x == 6,
                  'multiplier': 3.8},
        'bowling': {'text': "🎳 *Боулинг*\n\nКоэффициент: x3.8", 'emoji': '🎳', 'win_cond': lambda x: x == 6,
                    'multiplier': 3.8},
        'football': {'text': "⚽️ *Футбол*\n\nКоэффициент: x1.9", 'emoji': '⚽️', 'win_cond': lambda x: x >= 4,
                     'multiplier': 1.9},
        'basketball': {'text': "🏀 *Баскетбол*\n\nКоэффициент: x1.9", 'emoji': '🏀', 'win_cond': lambda x: x >= 4,
                       'multiplier': 1.9},
        'slots': {'text': "🎰 *Слоты*\n\nКоэффициент: переменный", 'emoji': '🎰',
                  'win_cond': lambda x: x in [1, 22, 43, 64], 'multiplier': 15}
    }

    for game_type, config in game_handlers.items():
        @bot.callback_query_handler(func=lambda call, gt=game_type: call.data == f'{gt}_btn')
        def game_handler(call, gt=game_type, conf=config):
            user_id = call.from_user.id
            user_game_states[user_id] = {'game': gt, 'stage': 'waiting_currency'}

            bot.edit_message_text(
                f"{conf['text']}\n\nВыберите валюту:",
                call.message.chat.id,
                call.message.message_id,
                parse_mode='Markdown',
                reply_markup=crypto_currency_menu('back_to_main')
            )
            bot.answer_callback_query(call.id)