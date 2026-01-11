import sqlite3
from typing import List, Optional

class AnswerCache:
    def __init__(self, db_path: str = 'answer_cache.db'):
        self.conn = sqlite3.connect(db_path)
        self._create_table()

    def _create_table(self):
        with self.conn:
            self.conn.execute('''
                CREATE TABLE IF NOT EXISTS answers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    word TEXT NOT NULL,
                    answer TEXT NOT NULL
                )
            ''')

    def add_answer(self, word: str, answer: str):
        with self.conn:
            self.conn.execute('INSERT INTO answers (word, answer) VALUES (?, ?)', (word, answer))

    def get_answers(self, word: str) -> List[str]:
        cur = self.conn.cursor()
        cur.execute('SELECT answer FROM answers WHERE word = ?', (word,))
        return [row[0] for row in cur.fetchall()]

    def delete_answer(self, word: str, answer: str):
        with self.conn:
            self.conn.execute('DELETE FROM answers WHERE word = ? AND answer = ?', (word, answer))

    def close(self):
        self.conn.close()
