import re
from datetime import datetime

# --- Tiny memory store ---
memory = {
    "user_name": None,
    "last_intent": None,
    "facts": {}  # e.g., {"favorite_color": "blue"}
}

# --- Helpers ---
def match(patterns, text):
    text = text.lower().strip()
    return any(re.search(p, text) for p in patterns)

def extract_name(text):
    m = re.search(r"\b(i am|i'm|my name is)\s+([A-Za-z\-\']+)", text, flags=re.I)
    return m.group(2) if m else None

# --- Intents ---
INTENTS = [
    {
        "name": "greet",
        "patterns": [r"\bhi\b", r"\bhello\b", r"\bhey\b", r"\bgood (morning|afternoon|evening)\b"],
        "handler": lambda text: f"Hey{', ' + memory['user_name'] if memory['user_name'] else ''}! How can I help?"
    },
    {
        "name": "get_time",
        "patterns": [r"\bwhat(?:'s| is)? the time\b", r"\bcurrent time\b", r"\btime now\b"],
        "handler": lambda text: f"It’s {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}."
    },
    {
        "name": "get_date",
        "patterns": [r"\bwhat(?:'s| is)? the date\b", r"\btoday(?:'s)? date\b"],
        "handler": lambda text: f"Today is {datetime.now().strftime('%A, %B %d, %Y')}."
    },
    {
        "name": "set_name",
        "patterns": [r"\b(i am|i'm|my name is)\b"],
        "handler": lambda text: set_name_handler(text)
    },
    {
        "name": "remember_favorite_color",
        "patterns": [r"\bmy favorite color is\b", r"\bi like the color\b"],
        "handler": lambda text: remember_color_handler(text)
    },
    {
        "name": "recall_favorite_color",
        "patterns": [r"\bwhat(?:'s| is)? my favorite color\b", r"\bremember my color\b"],
        "handler": lambda text: recall_color_handler()
    },
    {
        "name": "faq_nlp",
        "patterns": [r"\bwhat is nlp\b", r"\bnlp\b.*\bmean\b"],
        "handler": lambda text: "NLP (Natural Language Processing) is the field of AI that helps computers understand and generate human language."
    },
    {
        "name": "goodbye",
        "patterns": [r"\bbye\b", r"\bexit\b", r"\bquit\b", r"\bsee you\b"],
        "handler": lambda text: "Bye! 👋"
    },
]

def set_name_handler(text):
    name = extract_name(text)
    if name:
        memory["user_name"] = name
        return f"Nice to meet you, {name}! I’ll remember your name."
    return "Got it — what should I call you?"

def remember_color_handler(text):
    m = re.search(r"(?:my favorite color is|i like the color)\s+([A-Za-z]+)", text, flags=re.I)
    if m:
        color = m.group(1)
        memory["facts"]["favorite_color"] = color
        return f"Saved. I’ll remember your favorite color is {color}."
    return "Tell me like: “My favorite color is blue.”"

def recall_color_handler():
    color = memory["facts"].get("favorite_color")
    return f"Your favorite color is {color}." if color else "I don’t have that yet. Tell me: “My favorite color is …”"

def detect_intent(text):
    for intent in INTENTS:
        if match(intent["patterns"], text):
            return intent
    return None

def respond(text):
    intent = detect_intent(text)
    if intent:
        memory["last_intent"] = intent["name"]
        reply = intent["handler"](text) if callable(intent["handler"]) else intent["handler"]
        return reply
    # Fallback
    return (
        "Hmm, I’m not sure I got that. You can try:\n"
        "• “Hi”\n"
        "• “What’s the time?”\n"
        "• “My name is Alice”\n"
        "• “My favorite color is blue”\n"
        "• “What is NLP?”"
    )

def main():
    print("SimpleBot 🤖 — type 'bye' to quit.")
    while True:
        user = input("> ").strip()
        if not user:
            continue
        reply = respond(user)
        print(reply)
        if memory.get("last_intent") == "goodbye":
            break

if __name__ == "__main__":
    main()
