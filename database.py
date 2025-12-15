import sqlite3

def get_connection():
    return sqlite3.connect(r"C:\Users\admin\OneDrive\Desktop\PILT\data\study_logs.db")

def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT,
            minutes INTEGER,
            difficulty INTEGER,
            notes TEXT,
            date TEXT
        )
    """)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_table()
    print("Database created successfully!")

