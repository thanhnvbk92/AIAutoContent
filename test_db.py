from src.database.manager import DatabaseManager
from src.database.models import Topic

def test_db_operations():
    db = DatabaseManager()
    
    print("--- Testing Topic Creation ---")
    topic = db.create_topic(keyword="AI Automation", description="Learning how to automate content with AI")
    print(f"Created Topic: {topic.keyword} (ID: {topic.id})")

    print("\n--- Testing Topic Retrieval ---")
    retrieved = db.get_topic_by_keyword("AI Automation")
    if retrieved:
        print(f"Retrieved Topic: {retrieved.keyword}")
    else:
        print("Topic not found!")

    print("\n--- Testing Pending Topics ---")
    pending = db.get_pending_topics()
    print(f"Pending topics count: {len(pending)}")

    # Clean up (Optional - for testing purposes only)
    # with db.get_session() as session:
    #     session.delete(retrieved)
    #     session.commit()

if __name__ == "__main__":
    test_db_operations()
