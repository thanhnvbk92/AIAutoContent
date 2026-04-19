from sqlalchemy import text
from src.database.session import engine

def update_schema():
    print("Updating database schema...")
    with engine.connect() as conn:
        try:
            # Check if using PostgreSQL or SQLite
            dialect = engine.url.get_dialect().name
            if dialect == 'postgresql':
                conn.execute(text('ALTER TABLE topics ADD COLUMN IF NOT EXISTS completed_at TIMESTAMP'))
            else:
                # SQLite doesn't support IF NOT EXISTS for columns in many versions
                # Just try to add it and catch if it fails
                try:
                    conn.execute(text('ALTER TABLE topics ADD COLUMN completed_at DATETIME'))
                except Exception as e:
                    print(f"Note: Could not add column (it might already exist): {e}")
            
            conn.commit()
            print("Database schema updated successfully.")
        except Exception as e:
            print(f"Error updating schema: {e}")

if __name__ == "__main__":
    update_schema()
