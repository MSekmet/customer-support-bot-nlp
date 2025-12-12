import json, re, unicodedata
from pathlib import Path

DATA = json.loads(
    Path(__file__).with_name("intents.json").read_text(encoding="utf-8")
)["intents"]

def normalize(s: str) -> str:
    s = s.lower().strip()
    s = ''.join(c for c in unicodedata.normalize('NFD', s)
                if unicodedata.category(c) != 'Mn')
    s = re.sub(r"[^a-z0-9ğüşöçıİçöşğü ]", " ", s)
    s = re.sub(r"\s+", " ", s)
    return s

STOP = set("""
ve veya ile için hakkında nasıl nedir mı mi mu mü mıy miy muy müy
ya da ki de da
""".split())

def tokenize(s: str):
    raw = [t for t in normalize(s).split() if t and t not in STOP]
    ROOTS = [
        "adres", "konum", "ofis",
        "urun", "cerebro", "chatbot", "converse", "marketplace",
        "saat", "mesai",
        "iletisim", "telefon", "mail", "eposta",
        "demo", "destek", "randevu"
    ]
    def stem(t: str) -> str:
        for r in ROOTS:
            if r in t:
                return r
        return t
    return [stem(t) for t in raw]

def jaccard(a, b):
    A, B = set(a), set(b)
    if not A and not B:
        return 0.0
    return len(A & B) / len(A | B)

def detect_intent(user_text: str, threshold: float = 0.15):
    toks = tokenize(user_text)
    KEYMAP = {
        "adres": "address", "konum": "address", "ofis": "address",
        "saat": "hours", "mesai": "hours",
        "urun": "products", "cerebro": "products", "chatbot": "products",
        "converse": "products", "marketplace": "products",
        "iletisim": "contact", "telefon": "contact", "mail": "contact", "eposta": "contact",
        "demo": "demo", "destek": "demo", "randevu": "demo"
    }
    for t in toks:
        if t in KEYMAP:
            return KEYMAP[t], 1.0

    best_name, best_score = None, 0.0
    for intent in DATA:
        ex_scores = [jaccard(toks, tokenize(ex)) for ex in intent.get("examples", [])]
        score = max(ex_scores) if ex_scores else 0.0
        if score > best_score:
            best_name, best_score = intent["name"], score

    if best_name and best_score >= threshold:
        return best_name, round(best_score, 3)
    return "fallback", 0.0

def extract_entities(user_text: str):
    email = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", user_text)
    phone = re.search(r"\+?\d[\d\s()-]{7,}", user_text)
    return {"email": email.group(0) if email else None,
            "phone": phone.group(0) if phone else None}

class SessionState:
    def __init__(self):
        self.last_intent = None
        self.profile = {"name": None, "email": None, "phone": None}

def pick_response(intent_name: str):
    for intent in DATA:
        if intent["name"] == intent_name:
            reps = intent.get("responses", [])
            return reps[0] if reps else "Anlayamadım."
    for intent in DATA:
        if intent["name"] == "fallback":
            return intent["responses"][0]
    return "Üzgünüm, yardımcı olamadım."

def respond(user_text: str, state: SessionState):
    intent, score = detect_intent(user_text)
    ents = extract_entities(user_text)

    if ents["email"]: state.profile["email"] = ents["email"]
    if ents["phone"]: state.profile["phone"] = ents["phone"]

    reply = pick_response(intent)

    if intent == "contact":
        extra = []
        if state.profile["email"]: extra.append(f"E-posta algılandı: {state.profile['email']}")
        if state.profile["phone"]: extra.append(f"Telefon algılandı: {state.profile['phone']}")
        if extra: reply += "\n" + " | ".join(extra)

    state.last_intent = intent
    return {"reply": reply, "intent": intent, "score": score, "entities": ents, "state": state.profile}
