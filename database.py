import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "finance.db"


@contextmanager
def _db():
    """Open a connection, commit on success, roll back on error, always close."""
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def create_connection():
    try:
        return sqlite3.connect(DB_PATH)
    except sqlite3.Error as e:
        print(f"Database connection error: {e}")
        return None


def create_table(conn):
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id TEXT PRIMARY KEY,
            amount REAL,
            category TEXT,
            date TEXT,
            description TEXT,
            transaction_type TEXT
        )
    ''')
    conn.commit()


def create_budget_table():
    with _db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                month TEXT NOT NULL,
                UNIQUE(category, month)
            )
        """)


def init_db():
    """Create every table the app needs (safe to call repeatedly)."""
    conn = create_connection()
    if conn:
        try:
            create_table(conn)
        finally:
            conn.close()
    create_budget_table()


# ---------- transactions ----------

def insert_transaction(conn, transaction):
    try:
        conn.execute('''
            INSERT INTO transactions
            (transaction_id, amount, category, date, description, transaction_type)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            transaction.transaction_id,
            transaction.amount,
            transaction.category,
            transaction.date,
            transaction.description,
            transaction.transaction_type
        ))
        conn.commit()
        return True

    except sqlite3.Error as e:
        conn.rollback()
        print("Database error:", e)
        return False


def get_all_transactions(conn):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM transactions")
        return cursor.fetchall()
    except sqlite3.Error as e:
        print("Database error:", e)
        return None


def delete_transaction(conn, transaction_id):
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM transactions WHERE transaction_id = ?",
            (transaction_id,)
        )
        conn.commit()
        return cursor.rowcount > 0

    except sqlite3.Error as e:
        conn.rollback()
        print("Database error while deleting:", e)
        return False


def update_transaction(conn, transaction):
    try:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE transactions
            SET amount = ?, category = ?, date = ?,
                description = ?, transaction_type = ?
            WHERE transaction_id = ?
        ''', (
            transaction.amount,
            transaction.category,
            transaction.date,
            transaction.description,
            transaction.transaction_type,
            transaction.transaction_id
        ))
        conn.commit()
        return cursor.rowcount > 0

    except sqlite3.Error as e:
        conn.rollback()
        print("Database error while updating:", e)
        return False


# ---------- budgets ----------

def add_budget(category, amount, month):
    with _db() as conn:
        conn.execute("""
            INSERT INTO budgets (category, amount, month)
            VALUES (?, ?, ?)
            ON CONFLICT(category, month)
            DO UPDATE SET amount = excluded.amount
        """, (category, amount, month))


def get_budgets(month):
    with _db() as conn:
        return conn.execute("""
            SELECT category, amount
            FROM budgets
            WHERE month = ?
        """, (month,)).fetchall()


def get_monthly_expenses(month):
    with _db() as conn:
        return conn.execute("""
            SELECT category, SUM(amount)
            FROM transactions
            WHERE transaction_type = 'expense'
            AND strftime('%Y-%m', date) = ?
            GROUP BY category
        """, (month,)).fetchall()


def delete_budget(category, month):
    with _db() as conn:
        conn.execute("""
            DELETE FROM budgets
            WHERE category = ? AND month = ?
        """, (category, month))


if __name__ == "__main__":
    init_db()
    print("Database ready.")
