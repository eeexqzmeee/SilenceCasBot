from dotenv import load_dotenv
import os

load_dotenv()

class Config:
    BOT_TOKEN = os.getenv('BOT_TOKEN')
    CHANNEL_ID = os.getenv('CHANNEL_ID')
    CRYPTO_BOT_TOKEN = os.getenv('CRYPTO_BOT_TOKEN')