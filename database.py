import sqlite3
import datetime
import os

class AlyaDatabase:
    def __init__(self, db_name="alyagpt.db"):
        self.db_path = os.path.join(os.path.dirname(__file__), db_name)
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        self._create_tables()

    def _create_tables(self):
        # Users table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # Chat history table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        # Usage limit table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS usage (
                user_id INTEGER,
                day DATE,
                count INTEGER DEFAULT 0,
                PRIMARY KEY (user_id, day),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        self.conn.commit()

    def register_user(self, name, age):
        self.cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", (name, age))
        self.conn.commit()
        return self.cursor.lastrowid

    def get_user(self):
        self.cursor.execute("SELECT * FROM users LIMIT 1")
        return self.cursor.fetchone()

    def save_message(self, user_id, role, content):
        self.cursor.execute("INSERT INTO messages (user_id, role, content) VALUES (?, ?, ?)", (user_id, role, content))
        self.conn.commit()

    def get_history(self, user_id, limit=50):
        self.cursor.execute("SELECT role, content FROM messages WHERE user_id = ? ORDER BY timestamp DESC LIMIT ?", (user_id, limit))
        history = self.cursor.fetchall()
        return history[::-1] # Return in chronological order

    def check_and_update_usage(self, user_id, limit=250):
        today = datetime.date.today().isoformat()
        self.cursor.execute("SELECT count FROM usage WHERE user_id = ? AND day = ?", (user_id, today))
        result = self.cursor.fetchone()
        
        if result:
            count = result[0]
            if count >= limit:
                return False, count
            self.cursor.execute("UPDATE usage SET count = count + 1 WHERE user_id = ? AND day = ?", (user_id, today))
        else:
            self.cursor.execute("INSERT INTO usage (user_id, day, count) VALUES (?, ?, 1)", (user_id, today))
            count = 0
            
        self.conn.commit()
        return True, count + 1

    def close(self):
        self.conn.close()
