import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = "trading_journal.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS trades
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  date TEXT,
                  symbol TEXT,
                  transaction_type TEXT,
                  quantity INTEGER,
                  price REAL,
                  pnl REAL DEFAULT 0.0,
                  status TEXT DEFAULT 'OPEN')''')
    conn.commit()
    conn.close()

def log_trade(symbol, trans_type, qty, price):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO trades (date, symbol, transaction_type, quantity, price, status) VALUES (?, ?, ?, ?, ?, ?)",
              (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), symbol, trans_type, qty, price, 'OPEN'))
    conn.commit()
    conn.close()

def get_trades():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM trades ORDER BY date DESC", conn)
    conn.close()
    return df
