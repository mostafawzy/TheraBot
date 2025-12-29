from typing import List

CRISIS_KEYWORDS : List[str] = [
    "susicide", "kill myself", "end my life", "want to die", "can't go on",
    "hopeless", "worthless", "no reason to live", "give up", "self-harm",
    "cut myself", "overdose", "take my life", "feel trapped", "alone",
    "depressed", "anxious", "panic attack", "mental breakdown", "cry for help"]

SAFE_RESPONSE = ("I'm really sorry to hear that you're feeling this way. It might help to talk to a mental health professional who can provide you with the support you need. Remember, you're not alone, and there are people who care about you and want to help."
                 " If you're in immediate danger, please reach out to emergency services or a crisis hotline in your area."
                 "also, consider talking to close friends or family members about how you're feeling."
                 " Here are some resources that might be helpful:\n"

                 )

def check_for_crisis(user_input: str) -> bool:
    """Check if the user input contains any crisis keywords."""
    user_input_lower = user_input.lower()
    for keyword in CRISIS_KEYWORDS:
        if keyword in user_input_lower:
            return True
    return False