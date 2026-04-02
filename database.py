import sqlite3
from datetime import datetime

DATABASE = 'events.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # Events table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            date TEXT NOT NULL,
            venue TEXT NOT NULL,
            capacity INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Registrations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (event_id) REFERENCES events (id),
            UNIQUE(event_id, email)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_event(event_id):
    conn = get_db()
    event = conn.execute('SELECT * FROM events WHERE id = ?', (event_id,)).fetchone()
    conn.close()
    return event

def get_all_events():
    conn = get_db()
    events = conn.execute('SELECT * FROM events ORDER BY date').fetchall()
    conn.close()
    return events

def create_event(name, description, date, venue, capacity):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO events (name, description, date, venue, capacity) VALUES (?, ?, ?, ?, ?)',
        (name, description, date, venue, capacity)
    )
    conn.commit()
    conn.close()

def get_registration_count(event_id):
    conn = get_db()
    count = conn.execute(
        'SELECT COUNT(*) FROM registrations WHERE event_id = ?', (event_id,)
    ).fetchone()[0]
    conn.close()
    return count

def register_for_event(event_id, name, email, phone):
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'INSERT INTO registrations (event_id, name, email, phone) VALUES (?, ?, ?, ?)',
            (event_id, name, email, phone)
        )
        conn.commit()
        conn.close()
        return True, "Registration successful!"
    except sqlite3.IntegrityError:
        conn.close()
        return False, "This email is already registered for this event."

def get_registrations(event_id):
    conn = get_db()
    registrations = conn.execute(
        'SELECT * FROM registrations WHERE event_id = ? ORDER BY registered_at',
        (event_id,)
    ).fetchall()
    conn.close()
    return registrations

def delete_event(event_id):
    conn = get_db()
    conn.execute('DELETE FROM registrations WHERE event_id = ?', (event_id,))
    conn.execute('DELETE FROM events WHERE id = ?', (event_id,))
    conn.commit()
    conn.close()

def delete_registration(reg_id):
    conn = get_db()
    conn.execute('DELETE FROM registrations WHERE id = ?', (reg_id,))
    conn.commit()
    conn.close()
