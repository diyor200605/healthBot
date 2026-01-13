import sqlite3


def init_db():
    with sqlite3.connect("users.db") as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS symptoms (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                symptoms TEXT,
                duration TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """
        )


def add_symptoms(user_id, symptoms, duration, time):
    with sqlite3.connect("users.db") as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO symptoms (user_id, symptoms, duration, timestamp)
            VALUES (?, ?, ?, ?)
        """,
            (user_id, symptoms, duration, time),
        )


def show_symptoms(user_id):
    with sqlite3.connect("users.db") as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT symptoms, duration, timestamp FROM symptoms WHERE user_id = ? ORDER BY timestamp DESC",
            (user_id,),
        )
        return cursor.fetchall()
