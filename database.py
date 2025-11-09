# database.py
import os
import logging


class Database:
    def __init__(self):
        database_url = os.getenv('DATABASE_URL')

        if database_url and database_url.startswith('postgresql://'):
            # Для PostgreSQL на Render/Heroku
            try:
                import psycopg2
                self.conn = psycopg2.connect(database_url, sslmode='require')
                self.is_postgres = True
                print("✅ Подключено к PostgreSQL")
            except Exception as e:
                print(f"❌ Ошибка PostgreSQL: {e}")
                # Fallback to SQLite
                self._setup_sqlite()
        else:
            # Локальная SQLite для разработки
            self._setup_sqlite()

        self.create_tables()

    def _setup_sqlite(self):
        """Настройка SQLite соединения"""
        import sqlite3
        self.conn = sqlite3.connect('casino.db', check_same_thread=False)
        self.is_postgres = False
        print("✅ Подключено к SQLite")

    def create_tables(self):
        cursor = self.conn.cursor()

        if self.is_postgres:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id BIGINT PRIMARY KEY, 
                    username TEXT,
                    games_played INTEGER DEFAULT 0,
                    games_won INTEGER DEFAULT 0,
                    games_lost INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS game_history (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT,
                    bet_amount REAL,
                    win_amount REAL,
                    game_type TEXT,
                    currency TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
        else:
            cursor.execute('''CREATE TABLE IF NOT EXISTS users
                (user_id INTEGER PRIMARY KEY, 
                 username TEXT,
                 games_played INTEGER DEFAULT 0,
                 games_won INTEGER DEFAULT 0,
                 games_lost INTEGER DEFAULT 0,
                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

            cursor.execute('''CREATE TABLE IF NOT EXISTS game_history
                (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 user_id INTEGER,
                 bet_amount REAL,
                 win_amount REAL,
                 game_type TEXT,
                 currency TEXT,
                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

        self.conn.commit()

    def create_user(self, user_id, username):
        try:
            cursor = self.conn.cursor()
            if self.is_postgres:
                cursor.execute(
                    "INSERT INTO users (user_id, username) VALUES (%s, %s) ON CONFLICT (user_id) DO NOTHING",
                    (user_id, username)
                )
            else:
                cursor.execute(
                    "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
                    (user_id, username)
                )
            self.conn.commit()
            return True
        except Exception as e:
            logging.error(f"Error creating user: {e}")
            return False

    def get_user_stats(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()

        if user:
            return {
                'user_id': user[0],
                'username': user[1],
                'games_played': user[2],
                'games_won': user[3],
                'games_lost': user[4]
            }
        return None

    def record_game(self, user_id, bet_amount, win_amount, game_type, currency):
        try:
            cursor = self.conn.cursor()

            cursor.execute('''UPDATE users SET 
                           games_played = games_played + 1,
                           games_won = games_won + ?,
                           games_lost = games_lost + ? 
                           WHERE user_id = ?''',
                           (1 if win_amount > 0 else 0, 1 if win_amount == 0 else 0, user_id))

            cursor.execute('''INSERT INTO game_history 
                           (user_id, bet_amount, win_amount, game_type, currency) 
                           VALUES (?, ?, ?, ?, ?)''',
                           (user_id, bet_amount, win_amount, game_type, currency))

            self.conn.commit()
            return True
        except Exception as e:
            logging.error(f"Error recording game: {e}")
            return False

    def get_game_history(self, user_id, limit=10):
        cursor = self.conn.cursor()
        cursor.execute('''SELECT bet_amount, win_amount, game_type, currency, created_at 
                       FROM game_history 
                       WHERE user_id = ? 
                       ORDER BY created_at DESC 
                       LIMIT ?''', (user_id, limit))
        return cursor.fetchall()