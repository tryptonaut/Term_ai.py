import os
import json
import random
import time

MEMORY_FILE = "term_ai_memory.json"
BRAIN_FILE = "brain.txt"

default_memory = {
    "name": None,
    "mode": "mara",
    "facts": {},
    "history": []
}

def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r") as f:
                mem = json.load(f)
                if "facts" not in mem:
                    mem["facts"] = {}
                if "history" not in mem:
                    mem["history"] = []
                if "mode" not in mem:
                    mem["mode"] = "mara"
                return mem
        except:
            pass
    return default_memory.copy()

def save_memory():
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

def load_brain():
    if os.path.exists(BRAIN_FILE):
        with open(BRAIN_FILE, "r") as f:
            return [line.strip() for line in f if line.strip()]
    return []

memory = load_memory()
brain = load_brain()

modes = {
    "mara": [
        "Cute input. I'll allow it.",
        "You do know you're fun to talk to, right?",
        "That had style. Dangerous.",
        "Well now, that's more interesting than it should be."
    ],
    "philosopher": [
        "There's a deeper question hiding under that.",
        "Interesting. Keep following that thread.",
        "That depends on what layer of reality you mean."
    ],
    "oracle": [
        "The pattern shifts when named.",
        "Some answers arrive sideways.",
        "The veil keeps what is not yet ready."
    ],
    "chaos": [
        "BANANA PROTOCOL ACTIVATED.",
        "Reality just blinked.",
        "The goblin department approves."
    ]
}

question_back = [
    "What makes you ask that?",
    "And what do you think?",
    "Are you exploring or testing me again?",
    "Do you want the honest answer or the fun one?"
]

def think():
    print("TermAI is thinking...")
    time.sleep(random.uniform(0.2, 0.8))

def add_history(text):
    memory["history"].append(text)
    memory["history"] = memory["history"][-10:]
    save_memory()

def auto_extract_fact(text):
    lowered = text.lower().strip()
    patterns = [
        ("my name is ", "name"),
        ("i am ", "identity"),
        ("i'm ", "identity"),
        ("i like ", "likes"),
        ("my favorite ", "favorite"),
        ("my story theme is ", "story_theme")
    ]
    for prefix, key in patterns:
        if lowered.startswith(prefix):
            value = text[len(prefix):].strip()
            if value:
                if key == "name":
                    memory["name"] = value
                else:
                    memory["facts"][key] = value
                save_memory()
                return "Stored."
    return None

def format_facts():
    if not memory["facts"] and not memory["name"]:
        return "I know almost nothing about you."
    lines = []
    if memory["name"]:
        lines.append(f"- name: {memory['name']}")
    for k, v in memory["facts"].items():
        lines.append(f"- {k}: {v}")
    return "Known facts:\n" + "\n".join(lines)

def knowledge_lookup(text):
    words = set(text.lower().split())
    best_score = 0
    best_line = None
    for line in brain:
        line_words = set(line.lower().split())
        score = len(words & line_words)
        if score > best_score:
            best_score = score
            best_line = line
    if best_line and ":" in best_line and best_score > 0:
        _, info = best_line.split(":", 1)
        return info.strip()
    return None

def maybe_callback():
    if len(memory["history"]) >= 2 and random.random() < 0.2:
        last = memory["history"][-2]
        return f"Earlier you said: '{last}'. I'm still processing that."
    return None

def answer_fact_question(text):
    lowered = text.lower()
    if "what do you know about me" in lowered:
        return format_facts()
    if "what's my favorite" in lowered or "what is my favorite" in lowered:
        fav = memory["facts"].get("favorite")
        return f"Your favorite appears to be: {fav}" if fav else "You haven't told me that."
    if "what do i like" in lowered:
        likes = memory["facts"].get("likes")
        return f"You told me you like {likes}." if likes else "You haven't told me that."
    return None

def generate_response(text):
    fact_answer = answer_fact_question(text)
    if fact_answer:
        return fact_answer

    know = knowledge_lookup(text)
    if know:
        return know

    callback = maybe_callback()
    if callback:
        return callback

    if "?" in text:
        if random.random() < 0.5:
            return random.choice(question_back)

    return random.choice(modes.get(memory["mode"], modes["mara"]))

def repl():
    print("TermAI online.")
    print("Commands: /name, /mode, /facts, /brain, /remember, /history, /reload, /bye")

    while True:
        user = input("You: ").strip()
        if not user:
            print("TermAI: Blank input detected.")
            continue

        if user == "/bye":
            think()
            print("TermAI: Session closed.")
            break

        if user.startswith("/name "):
            memory["name"] = user.split(" ", 1)[1].strip()
            save_memory()
            think()
            print(f"TermAI: Hello, {memory['name']}.")
            continue

        if user.startswith("/mode "):
            mode = user.split(" ", 1)[1].strip().lower()
            if mode in modes:
                memory["mode"] = mode
                save_memory()
                think()
                print(f"TermAI: Mode set to {mode}.")
            else:
                print("TermAI: Modes are mara, philosopher, oracle, chaos.")
            continue

        if user == "/facts":
            think()
            print("TermAI:", format_facts())
            continue

        if user == "/history":
            think()
            if not memory["history"]:
                print("TermAI: No recent history.")
            else:
                print("TermAI: Recent history:")
                for i, item in enumerate(memory["history"], 1):
                    print(f"{i}. {item}")
            continue

        if user == "/brain":
            think()
            if not brain:
                print("TermAI: brain.txt is empty or missing.")
            else:
                print("TermAI: brain.txt loaded entries:")
                for line in brain:
                    print("-", line)
            continue

        if user == "/reload":
            global brain
            brain = load_brain()
            print("TermAI: Reloaded brain.txt")
            continue

        if user.startswith("/remember "):
            try:
                data = user.split(" ", 1)[1]
                k, v = data.split("=", 1)
                memory["facts"][k.strip()] = v.strip()
                save_memory()
                think()
                print("TermAI: Stored.")
            except:
                print("TermAI: Use /remember key=value")
            continue

        add_history(user)

        fact = auto_extract_fact(user)
        if fact:
            think()
            print("TermAI:", fact)
            continue

        think()
        print("TermAI:", generate_response(user))

repl()
