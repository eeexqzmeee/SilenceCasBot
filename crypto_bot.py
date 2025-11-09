# crypto_bot.py
import requests
import time
from config import Config

class CryptoBot:
    def __init__(self):
        self.token = Config.CRYPTO_BOT_TOKEN
        self.base_url = "https://pay.crypt.bot/api/"

    def _make_request(self, method, endpoint, data=None):
        headers = {
            'Crypto-Pay-API-Token': self.token,
            'Content-Type': 'application/json'
        }
        url = f"{self.base_url}{endpoint}"

        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=data)
            else:
                response = requests.post(url, headers=headers, json=data)
            return response.json()
        except Exception as e:
            print(f"Crypto Bot API error: {e}")
            return None

    def create_invoice(self, amount, currency, description="Оплата ставки"):
        data = {
            'asset': currency.upper(),
            'amount': str(amount),
            'description': description,
            'paid_btn_url': 'https://t.me/silencecasinobot',
            'allow_comments': False,
            'allow_anonymous': False
        }
        return self._make_request('POST', 'createInvoice', data)

    def transfer(self, user_id, amount, currency):
        data = {
            'user_id': user_id,
            'asset': currency.upper(),
            'amount': str(amount),
            'spend_id': f'transfer_{user_id}_{int(time.time())}'
        }
        return self._make_request('POST', 'transfer', data)

    def get_balance(self):
        """Получает баланс криптобота"""
        return self._make_request('GET', 'getBalance')

    def get_exchange_rates(self):
        """Получает курсы валют"""
        return self._make_request('GET', 'getExchangeRates')

    def create_check(self, user_id, amount, currency):
        """Создает чек для выплаты"""
        data = {
            'asset': currency.upper(),
            'amount': str(amount),
            'user_id': user_id
        }
        return self._make_request('POST', 'createCheck', data)

crypto_bot = CryptoBot()