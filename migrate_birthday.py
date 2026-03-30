"""Migration script to add birthday column to users table"""
import sqlite3
import os

# Path to the database
db_path = os.path.join(os.path.dirname(__file__), 'instance', 'lifeOS.db')

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if column exists
    cursor.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'birthday' not in columns:
        print("Adding birthday column to users table...")
        cursor.execute("ALTER TABLE users ADD COLUMN birthday DATE")
        conn.commit()
        print("Successfully added birthday column!")
    else:
        print("birthday column already exists.")
    
    conn.close()
else:
    print(f"Database not found at {db_path}")
    print("The database will be created automatically when you run the app.")
