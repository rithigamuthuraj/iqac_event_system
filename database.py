import sqlite3

with sqlite3.connect('iqac.db') as conn:
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_name TEXT NOT NULL,
        event_type TEXT,
        event_date TEXT,
        venue TEXT,
        department TEXT,
        speaker TEXT,
        attendance_pdf_1st TEXT,
        attendance_pdf_2nd TEXT,
        photos TEXT,
        invitation TEXT,
        feedback TEXT,
        pdf_report TEXT
    )
    ''')
    conn.commit()

print("Database and table created successfully!")