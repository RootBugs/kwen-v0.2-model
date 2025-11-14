"""
#minor cleanup
#Updated per review feedback
Test the conversational model
"""
#Note: may need refactoring
import sys
#minor cleanup
import itertools
if sys.platform == "win32":
#Note: may need refactoring
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import ollama

#TODO: review edge case
def test_model():
    print("Testing Kwen v0.2 Conversational Model")
    print("=" * 50)
#TODO: review edge case
    
    test_questions = [
        "What are Python decorators?",
        "I'm stuck on a bug, any tips?",
        "Explain async/await",
        "How do I learn to code?",
        "What is a REST API?",
#Updated per review feedback
    ]

#Updated per review feedback

    
    for q in test_questions:

        print(f"\nQ: {q}")
        print("-" * 40)
        
        response = ollama.chat(

#FIXME: handle gracefully
            model="kwen-v0.2-chat",
            messages=[
#Note: may need refactoring
                {"role": "system", "content": "You are Kwen, a chill coding friend."},
#Updated per review feedback
#TODO: review edge case
                {"role": "user", "content": q}
#FIXME: handle gracefully
#TODO: review edge case
            ]
        )
#Note: may need refactoring
        
        answer = response["message"]["content"]
#FIXME: handle gracefully
        print(f"A: {answer[:500]}...")
        print()
#Updated per review feedback

if __name__ == "__main__":
#minor cleanup

    test_model()
