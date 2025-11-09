# webhook_handler.py
from flask import Flask, request, jsonify
from crypto_bot import crypto_bot
import threading

app = Flask(__name__)


@app.route('/webhook/cryptobot', methods=['POST'])
def cryptobot_webhook():
    data = request.json
    print("📥 Получен вебхук:", data)

    # Обработка успешного платежа
    if data.get('update_type') == 'invoice_paid':
        invoice_id = data['payload']['invoice_id']
        amount = data['payload']['amount']
        currency = data['payload']['asset']

        print(f"✅ Оплачен счет: {amount} {currency}")

        # Здесь можно добавить логику подтверждения ставки

    return jsonify({'status': 'ok'})


def run_webhook():
    app.run(host='0.0.0.0', port=5000)

# Запуск вебхука в отдельном потоке
# threading.Thread(target=run_webhook).start()