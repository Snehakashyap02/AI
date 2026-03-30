"""Database migration script to add new columns"""
from app import create_app, db

app = create_app()
with app.app_context():
    try:
        # Add new columns to users table (only if they don't exist)
        try:
            db.session.execute(db.text('ALTER TABLE users ADD COLUMN is_online BOOLEAN DEFAULT 0'))
            db.session.execute(db.text('ALTER TABLE users ADD COLUMN last_seen TIMESTAMP'))
            print('Added columns to users table')
        except Exception as e:
            if 'duplicate' in str(e).lower():
                print('Users table columns already exist, skipping...')
            else:
                raise
        
        # Add new columns to notes table for Chat with PDF feature
        try:
            db.session.execute(db.text('ALTER TABLE notes ADD COLUMN page_content TEXT'))
            db.session.execute(db.text('ALTER TABLE notes ADD COLUMN embeddings BLOB'))
            db.session.execute(db.text('ALTER TABLE notes ADD COLUMN is_indexed BOOLEAN DEFAULT 0'))
            db.session.execute(db.text('ALTER TABLE notes ADD COLUMN chat_history TEXT'))
            print('Added columns to notes table')
        except Exception as e:
            if 'duplicate' in str(e).lower():
                print('Notes table columns already exist, skipping...')
            else:
                raise
        
        db.session.commit()
        print('Database updated successfully!')
    except Exception as e:
        print(f'Error: {e}')
        db.session.rollback()
