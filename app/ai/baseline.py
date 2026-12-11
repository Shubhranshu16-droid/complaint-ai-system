import re
from typing import Dict, List, Tuple

SCRIPT_RANGES: List[Tuple[str, int, int]] = [
    ("Hindi / Devanagari", 0x0900, 0x097F),
    ("Bengali", 0x0980, 0x09FF),
    ("Odia", 0x0B00, 0x0B7F),
    ("Tamil", 0x0B80, 0x0BFF),
    ("Telugu", 0x0C00, 0x0C7F),
    ("Arabic", 0x0600, 0x06FF),
    ("Cyrillic", 0x0400, 0x04FF),
    ("Chinese / CJK", 0x4E00, 0x9FFF),
]

LATIN_STOPWORDS: Dict[str, set] = {
    "Spanish": {"el", "la", "los", "las", "que", "por", "para", "con", "mi", "factura", "problema", "no"},
    "French": {"le", "la", "les", "des", "est", "pour", "dans", "avec", "mon", "problème", "paiement"},
    "German": {"der", "die", "das", "und", "ist", "nicht", "für", "mit", "mein", "zahlung", "fehler"},
    "English": {"the", "is", "and", "to", "my", "for", "with", "not", "have", "from", "this", "error"},
}

CATEGORY_KEYWORDS: Dict[str, List[str]] = {
    "Billing & Payments": [
        "bill", "billing", "invoice", "charge", "charged", "refund", "payment",
        "card", "subscription", "fee", "overcharged", "receipt", "double charge",
        "भुगतान", "बिल", "रिफंड", "पैसा", "factura", "paiement",
    ],
    "Technical & Outage": [
        "error", "bug", "crash", "down", "outage", "500", "502", "504", "timeout",
        "slow", "broken", "api", "server", "portal", "not loading", "disconnect",
        "सर्वर", "एरर", "बंद", "काम नहीं", "fehler", "problème",
    ],
    "Account & Security": [
        "login", "password", "hacked", "unauthorized", "2fa", "locked", "account",
        "breach", "suspicious", "reset", "phishing", "access denied", "otp",
        "पासवर्ड", "लॉगिन", "खाता", "सुरक्षा",
    ],
    "Delivery & Logistics": [
        "delivery", "shipping", "courier", "package", "tracking", "late", "delayed",
        "damaged", "missing item", "order", "warehouse", "dispatch", "shipment",
        "डिलीवरी", "ऑर्डर", "सामान",
    ],
    "Service Quality": [
        "rude", "support", "agent", "unhelpful", "waiting", "response time",
        "manager", "poor service", "cancel", "complaint", "escalate",
    ],
}

URGENCY_KEYWORDS = {
    "high": [
        "urgent", "immediately", "critical", "emergency", "down", "outage",
        "blocked", "hacked", "fraud", "unauthorized", "breach", "double charge",
        "502", "500", "asap", "तुरंत", "गंभीर", "धोखाधड़ी",
    ],
    "medium": [
        "delayed", "late", "slow", "refund", "timeout", "issue", "broken",
        "cannot", "failed", "missing", "problem",
    ],
}

DEPARTMENT_ROUTING: Dict[str, str] = {
    "Billing & Payments": "Finance & Billing Ops",
    "Technical & Outage": "Tier-2 Engineering Support",
    "Account & Security": "Trust & Safety / SecOps",
    "Delivery & Logistics": "Supply Chain & Dispatch",
    "Service Quality": "Customer Experience Escalations",
    "General Inquiry": "Frontline Triage Desk",
}


def detect_language(text: str) -> str:
    """Detect language via Unicode script checks and stopword matching."""
    script_counts: Dict[str, int] = {}
    for ch in text:
        code = ord(ch)
        for lang_name, start, end in SCRIPT_RANGES:
            if start <= code <= end:
                script_counts[lang_name] = script_counts.get(lang_name, 0) + 1

    if script_counts:
        top_script = max(script_counts.items(), key=lambda x: x[1])
        if top_script[1] >= 2:
            return top_script[0]

    tokens = set(re.findall(r"[a-zA-ZÀ-ÿ]+", text.lower()))
    if not tokens:
        return "English"

    best_lang = "English"
    best_overlap = 0
    for lang, stopwords in LATIN_STOPWORDS.items():
        overlap = len(tokens.intersection(stopwords))
        if overlap > best_overlap:
            best_overlap = overlap
            best_lang = lang

    return best_lang


def classify_complaint(title: str, description: str) -> Tuple[str, str]:
    """Return (category, priority) using weighted keyword matching."""
    combined = f"{title} {title} {description}".lower()

    category_scores: Dict[str, int] = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in combined)
        if score > 0:
            category_scores[category] = score

    category = (
        max(category_scores.items(), key=lambda x: x[1])[0]
        if category_scores
        else "General Inquiry"
    )

    if any(kw in combined for kw in URGENCY_KEYWORDS["high"]):
        priority = "High"
    elif any(kw in combined for kw in URGENCY_KEYWORDS["medium"]):
        priority = "Medium"
    else:
        priority = "Low"

    return category, priority


def route_department(category: str, priority: str) -> str:
    """Map category and priority to an operational team."""
    base_dept = DEPARTMENT_ROUTING.get(category, "Frontline Triage Desk")
    if priority == "High" and category == "General Inquiry":
        return "Rapid Response Triage"
    return base_dept


def extractive_summary(title: str, description: str, max_chars: int = 180) -> str:
    """Generate a deterministic extractive summary from the highest-signal sentence."""
    clean_desc = " ".join(description.strip().split())
    if not clean_desc:
        return title.strip()

    sentences = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", clean_desc) if s.strip()]
    if not sentences:
        return clean_desc[:max_chars]

    all_keywords = {kw for kws in CATEGORY_KEYWORDS.values() for kw in kws}

    def sentence_score(idx_and_sent: Tuple[int, str]) -> Tuple[int, int]:
        idx, sent = idx_and_sent
        lower = sent.lower()
        kw_hits = sum(1 for kw in all_keywords if kw in lower)
        return (kw_hits, -idx)

    best_sentence = max(enumerate(sentences), key=sentence_score)[1]
    if len(best_sentence) <= max_chars:
        return best_sentence
    return best_sentence[: max_chars - 3].rstrip() + "..."


def run_baseline_pipeline(title: str, description: str) -> Dict[str, str]:
    """Execute complete deterministic rule-based NLP pipeline."""
    full_text = f"{title}. {description}"
    language = detect_language(full_text)
    category, priority = classify_complaint(title, description)
    department = route_department(category, priority)
    summary = extractive_summary(title, description)

    return {
        "language": language,
        "category": category,
        "priority": priority,
        "department": department,
        "summary": summary,
        "ai_mode": "baseline-rules",
    }
