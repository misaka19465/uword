import sqlite3
import csv
import sys

db_file = sys.argv[1] if len(sys.argv) > 1 else 'answer_cache.db'
csv_file = sys.argv[2] if len(sys.argv) > 2 else 'answers.csv'

conn = sqlite3.connect(db_file)
c = conn.cursor()
c.execute('SELECT id, word, answer FROM answers')
rows = c.fetchall()

with open(csv_file, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['id', 'word', 'answer'])
    writer.writerows(rows)

conn.close()
