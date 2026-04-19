from sqlalchemy import text
from src.database.session import engine
import sys

def migrate():
    try:
        with engine.connect() as conn:
            conn.execute(text('ALTER TABLE prompt_templates ADD COLUMN IF NOT EXISTS wp_category_id INTEGER;'))
            conn.commit()
            print("Successfully added wp_category_id to prompt_templates")
    except Exception as e:
        print(f"Error during migration: {e}")
        sys.exit(1)

if __name__ == "__main__":
    migrate()
