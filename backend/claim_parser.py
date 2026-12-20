"""
Claim Parser & Multilingual NLP Engine.
Extracts structured claims, detects language (English, Hindi, Hinglish, Tamil, etc.),
analyzes sentiment & urgency, and identifies copy-pasted refund abuse templates.
"""

import re

# Known syndicate / refund fraud boilerplate phrases commonly circulated in Telegram groups
KNOWN_FRAUD_TEMPLATES = [
    "received an unsealed empty box with missing serial number please refund immediately",
    "delivery boy ran away without waiting for otp package was empty",
    "seal was broken and inside there was only stones and tiles",
    "item not as described i want immediate chargeback if not refunded in 24 hours",
    "product was totally smashed into pieces box was crushed completely refund now",
    "unboxing video was corrupted kindly process refund without video proof"
]

# Multilingual keywords dictionary for fast classification & token matching
LANGUAGE_MARKERS = {
    "hindi_script": re.compile(r'[\u0900-\u097F]'),
    "tamil_script": re.compile(r'[\u0B80-\u0BFF]'),
    "hinglish_tokens": [
        "kharab", "toota", "toot", "chota", "bada", "nakli", "fake", "bekar",
        "phata", "khula", "courier", "wala", "nahi", "aaya", "bheja", "tha", "hai",
        "karo", "jaldi", "paise", "wapas", "kardo", "galat", "sahi", "dukaan"
    ]
}

REASON_KEYWORDS = {
    "damaged": ["damaged", "broken", "cracked", "shattered", "dented", "scratched", "toota", "kharab", "phata", "toot"],
    "wrong_size": ["size", "too small", "too big", "fit", "tight", "loose", "chota", "bada", "pinched", "narrow", "measurement"],
    "wrong_item": ["wrong item", "different item", "not what i ordered", "another product", "galat item", "doosra product"],
    "missing_parts": ["missing", "empty box", "accessory missing", "cable missing", "charger missing", "khali dabba", "gayab"],
    "not_as_described": ["not as described", "fake", "replica", "color different", "material cheap", "nakli", "dhoka"],
    "changed_mind": ["changed mind", "no longer needed", "do not want", "accidental order", "man badal gaya"]
}

def detect_language(text: str) -> str:
    """Detects primary language: Hindi, Tamil, Hinglish, or English."""
    if not text:
        return "English"
    
    if LANGUAGE_MARKERS["hindi_script"].search(text):
        return "Hindi (Devanagari)"
    if LANGUAGE_MARKERS["tamil_script"].search(text):
        return "Tamil"
    
    words = [w.lower() for w in re.findall(r'\b\w+\b', text)]
    hinglish_count = sum(1 for w in words if w in LANGUAGE_MARKERS["hinglish_tokens"])
    if len(words) > 0 and (hinglish_count / len(words)) >= 0.15:
        return "Hinglish (Hindi-English blend)"
        
    return "English"

def detect_claim_type(text: str, user_selected_reason: str = None) -> str:
    """Classifies claimed reason from message text with fallback to user selection."""
    text_lower = text.lower()
    scores = {}
    for r_type, keywords in REASON_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        scores[r_type] = score
    
    best_match = max(scores, key=scores.get)
    if scores[best_match] > 0:
        return best_match
    return user_selected_reason or "damaged"

def detect_template_reuse(text: str) -> tuple[bool, float, str]:
    """
    Checks if message matches known refund fraud boilerplate templates.
    Returns (is_template_suspicious, similarity_score, matched_sample)
    """
    if not text:
        return False, 0.0, ""
        
    cleaned = re.sub(r'[^a-zA-Z0-9\s]', '', text.lower()).strip()
    words = set(cleaned.split())
    if not words:
        return False, 0.0, ""
        
    max_sim = 0.0
    matched_phrase = ""
    for tpl in KNOWN_FRAUD_TEMPLATES:
        tpl_words = set(tpl.split())
        overlap = len(words.intersection(tpl_words))
        jaccard = overlap / float(len(words.union(tpl_words)))
        if jaccard > max_sim:
            max_sim = jaccard
            matched_phrase = tpl
            
    is_suspicious = max_sim >= 0.35 or len(text.strip()) > 180 and "chargeback" in cleaned and "immediate" in cleaned
    return is_suspicious, round(max_sim, 2), matched_phrase

def analyze_sentiment_and_urgency(text: str) -> tuple[str, str]:
    """Analyzes customer tone and urgency level."""
    t = text.lower()
    
    # Urgency
    urgent_words = ["urgent", "immediately", "asap", "jaldi", "now", "today", "threat", "police", "court", "chargeback"]
    urgency_hits = sum(1 for w in urgent_words if w in t)
    if urgency_hits >= 2 or "court" in t or "chargeback" in t:
        urgency = "critical"
    elif urgency_hits == 1:
        urgency = "high"
    else:
        urgency = "normal"
        
    # Sentiment
    aggressive_words = ["fraud", "cheater", "thieves", "chor", "bakwas", "loot", "court", "scam"]
    frustrated_words = ["angry", "bad", "disappointed", "poor", "waste", "irritated", "kharab", "dukh"]
    polite_words = ["please", "request", "kindly", "kripya", "thank you", "regards"]
    
    if any(w in t for w in aggressive_words):
        sentiment = "aggressive"
    elif any(w in t for w in frustrated_words):
        sentiment = "frustrated"
    elif any(w in t for w in polite_words):
        sentiment = "polite"
    else:
        sentiment = "neutral"
        
    return sentiment, urgency

def parse_claim(customer_message: str, selected_reason: str = "damaged") -> dict:
    """
    Main LLM / NLP claim parser pipeline producing structured claim telemetry.
    """
    text = (customer_message or "").strip()
    lang = detect_language(text)
    claim_type = detect_claim_type(text, selected_reason)
    is_template, tpl_score, matched_tpl = detect_template_reuse(text)
    sentiment, urgency = analyze_sentiment_and_urgency(text)
    
    # Extract entities
    entities = []
    if any(w in text.lower() for w in ["screen", "display", "glass"]):
        entities.append("Screen / Display Component")
    if any(w in text.lower() for w in ["cable", "pin", "wire", "port"]):
        entities.append("Connector / Cable Housing")
    if any(w in text.lower() for w in ["size", "toe", "heel", "fitting"]):
        entities.append("Shoe / Garment Fitting")
    if any(w in text.lower() for w in ["box", "seal", "tape", "package"]):
        entities.append("Outer Packaging / Tamper Seal")

    return {
        "original_message": text,
        "language": lang,
        "structured_claim_type": claim_type,
        "sentiment": sentiment,
        "urgency": urgency,
        "is_template_copy_paste": is_template,
        "template_similarity": tpl_score,
        "matched_syndicate_pattern": matched_tpl if is_template else None,
        "extracted_entities": entities,
        "summary": f"Customer claims '{claim_type}' in {lang} tone ({sentiment}, {urgency} urgency)."
    }
