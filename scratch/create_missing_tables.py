from src.database.models import Base
from src.database.session import engine
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_missing_tables():
    logger.info("Checking for missing tables and creating them...")
    try:
        # create_all will not drop or alter existing tables
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables verified/created successfully.")
    except Exception as e:
        logger.error(f"Error creating tables: {e}")

if __name__ == "__main__":
    create_missing_tables()
