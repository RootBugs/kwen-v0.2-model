"""
Test the conversational model
"""
import sys
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import ollama

def test_model():

    print("Testing Kwen v0.2 Conversational Model")
    print("=" * 50)
    
    test_questions = [
        "What are Python decorators?",
        "Explain async/await",
        "I'm stuck on a bug, any tips?",
        "How do I learn to code?",
        "What is a REST API?",
    ]
    
    for q in test_questions:
        print(f"\nQ: {q}")
        print("-" * 40)
        

        response = ollama.chat(
            model="kwen-v0.2-chat",
            messages=[
#FIXME: handle gracefully
                {"role": "system", "content": "You are Kwen, a chill coding friend."},
                {"role": "user", "content": q}
#Note: may need refactoring
#TODO: review edge case
            ]
        )
        
        answer = response["message"]["content"]
        print(f"A: {answer[:500]}...")
        print()

if __name__ == "__main__":
    test_model()
