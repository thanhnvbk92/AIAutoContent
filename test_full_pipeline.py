import os
from src.database.manager import DatabaseManager
from src.modules.content_generator import ContentGeneratorService

def test_full_pipeline():
    db = DatabaseManager()
    service = ContentGeneratorService()
    
    test_keyword = "The impact of Quantum Computing on Cybersecurity"
    
    print(f"--- Starting Full Pipeline Test ---")
    print(f"Step 1: Creating new topic: '{test_keyword}'")
    
    # 1. Create topic
    topic = db.create_topic(keyword=test_keyword, description="A test topic for end-to-end pipeline")
    print(f"Topic created with ID: {topic.id}")

    print(f"\nStep 2: Running Content Generator Service...")
    # 2. Run the service
    service.process_pending_topics()

    print(f"\nStep 3: Verifying results in Database...")
    # 3. Check results
    updated_topic = db.get_topic_by_keyword(test_keyword)
    
    if updated_topic and updated_topic.status == 'completed':
        print(f"✅ SUCCESS: Topic status is '{updated_topic.status}'")
        
        # Check if content exists
        if updated_topic.contents:
            content = updated_topic.contents[0]
            print(f"✅ SUCCESS: Content found!")
            print(f"   - Title: {content.title}")
            print(f"   - Body length: {len(content.body)} characters")
        else:
            print(f"❌ FAILURE: Topic marked completed but no content found in DB!")
    else:
        status = updated_topic.status if updated_topic else "Not Found"
        print(f"❌ FAILURE: Topic status is '{status}' (Expected 'completed')")

if __name__ == "__main__":
    test_full_pipeline()
