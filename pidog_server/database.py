import sqlite3
import json
import logging
from datetime import datetime

DB_FILE = 'pidog.db'

def get_db_connection(db_file=DB_FILE):
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_file=DB_FILE):
    conn = get_db_connection(db_file)
    # Enable Write-Ahead Logging for better concurrency
    conn.execute('PRAGMA journal_mode=WAL;')
    c = conn.cursor()

    # Commands table
    c.execute('''
        CREATE TABLE IF NOT EXISTS commands (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            command TEXT NOT NULL,
            args TEXT,
            status TEXT DEFAULT 'pending',
            result TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Sensor data table
    c.execute('''
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sensor_type TEXT NOT NULL,
            value TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Vision logs table
    c.execute('''
        CREATE TABLE IF NOT EXISTS vision_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()
    logging.info("Database initialized.")

def add_command(command, args=None, db_file=DB_FILE):
    conn = get_db_connection(db_file)
    c = conn.cursor()
    args_json = json.dumps(args) if args else None
    c.execute('INSERT INTO commands (command, args) VALUES (?, ?)', (command, args_json))
    conn.commit()
    cmd_id = c.lastrowid
    conn.close()
    return cmd_id

def get_pending_commands(db_file=DB_FILE):
    conn = get_db_connection(db_file)
    c = conn.cursor()
    c.execute("SELECT * FROM commands WHERE status = 'pending' ORDER BY created_at ASC")
    rows = c.fetchall()
    conn.close()
    return rows

def update_command_status(command_id, status, result=None, db_file=DB_FILE):
    conn = get_db_connection(db_file)
    c = conn.cursor()
    c.execute('''
        UPDATE commands
        SET status = ?, result = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', (status, result, command_id))
    conn.commit()
    conn.close()

def log_sensor_data(sensor_type, value, db_file=DB_FILE):
    conn = get_db_connection(db_file)
    c = conn.cursor()
    value_str = json.dumps(value) if not isinstance(value, str) else value
    c.execute('INSERT INTO sensor_data (sensor_type, value) VALUES (?, ?)', (sensor_type, value_str))

    # Cleanup old data (keep last 1000 records per sensor type to prevent disk fill)
    # In a production environment, this might be handled by a separate maintenance task
    c.execute('''
        DELETE FROM sensor_data
        WHERE id NOT IN (
            SELECT id FROM sensor_data
            WHERE sensor_type = ?
            ORDER BY timestamp DESC
            LIMIT 1000
        ) AND sensor_type = ?
    ''', (sensor_type, sensor_type))

    conn.commit()
    conn.close()

def log_vision(description, db_file=DB_FILE):
    conn = get_db_connection(db_file)
    c = conn.cursor()
    c.execute('INSERT INTO vision_logs (description) VALUES (?)', (description,))
    conn.commit()
    conn.close()
