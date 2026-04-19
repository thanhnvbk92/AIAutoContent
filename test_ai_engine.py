import os
from src.core.ai_engine import AIEngine
from dotenv import load_dotenv

load_dotenv()

def test_ai_generation():
    print("--- Initializing AI Engine ---")
    try:
        engine = AIEngine()
        print("AI Engine initialized successfully.")
    except Exception as e:
        print(f"Failed to initialize AI Engine: {e}")
        return

    topic = "The future of Artificial Intelligence in software engineering"
    print(f"\n--- Generating Content for Topic: '{topic}' ---")
    
    result = engine.generate_content(topic)
    
    if result["success"]:
        print("\n[SUCCESS] Content Generated!")
        print("-" * 30)
        print(f"TITLE: {result['title']}")
        print("-" * 30)
        print(f"BODY (first 500 chars):\n{result['body'][:500]}...")
        print("-" * 30)
        
        # Lưu thử ra file để kiểm tra format
        filename = "test_output.md"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"# {result['title']}\n\n")
            f.write(result['body'])
        print(f"\nFull content saved to {filename}")
    else:
        print(f"\n[FAILED] Error: {result['error']}")

if __name__ == "__main__":
    test_ai_generation()
