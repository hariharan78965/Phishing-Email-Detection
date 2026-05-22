"""
Feature extraction for phishing email detection.
Extracts 19 hand-crafted numeric features from raw email text.
"""

import re
import numpy as np

# ── Keyword lists ─────────────────────────────────────────────────────────────

PHISH_KEYWORDS = [
    "verify", "account", "suspended", "click", "immediately", "urgent",
    "password", "credit", "card", "ssn", "social security", "bank",
    "confirm", "expires", "claim", "prize", "winner", "free", "bitcoin",
    "wire transfer", "crypto", "private key", "cancel", "limited",
    "action required", "compromised", "freeze", "restore", "reactivate",
    "redelivery", "customs fee", "inheritance", "offshore", "login",
    "suspend", "blocked", "unauthorized",
]

SAFE_KEYWORDS = [
    "meeting", "team", "project", "report", "review", "schedule",
    "conference", "reminder", "update", "invoice", "attached", "calendar",
    "please", "thanks", "regards", "hi", "hello", "follow up", "feedback",
    "notes", "agenda", "discussion", "planning", "collaboration",
]

URGENCY_WORDS = [
    "immediately", "urgent", "now", "expires", "24 hours", "act",
    "final", "warning", "alert", "asap", "right away", "deadline",
    "tonight", "today", "within", "hours", "minutes",
]

SUSPICIOUS_TLDS = [
    ".tk", ".ml", ".ga", ".cf", ".xyz", ".gq", ".pw", ".top", ".work",
]

URL_PATTERN    = re.compile(r"https?://[^\s]+", re.IGNORECASE)
IP_URL_PATTERN = re.compile(r"https?://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}", re.IGNORECASE)

FEATURE_NAMES = [
    "url_count", "has_url", "has_suspicious_tld", "has_ip_url",
    "url_has_digits", "phish_keyword_hits", "safe_keyword_hits",
    "urgency_count", "exclamation_count", "question_count",
    "caps_ratio", "word_count", "avg_word_length",
    "has_ssn_request", "has_credit_card_request", "has_bank_request",
    "has_dollar_amount", "has_bitcoin_mention", "has_suspension_threat",
]


def extract_features(text: str) -> np.ndarray:
    """Return a 1-D numpy array of 19 numeric features."""
    lower = text.lower()
    urls  = URL_PATTERN.findall(text)

    url_count          = len(urls)
    has_url            = int(url_count > 0)
    has_suspicious_tld = int(any(tld in u.lower() for u in urls for tld in SUSPICIOUS_TLDS))
    has_ip_url         = int(bool(IP_URL_PATTERN.search(text)))
    url_has_digits     = int(any(re.search(r"\d{4,}", u) for u in urls))

    phish_hits   = sum(1 for kw in PHISH_KEYWORDS if kw in lower)
    safe_hits    = sum(1 for kw in SAFE_KEYWORDS  if kw in lower)
    urgency_count = sum(1 for w  in URGENCY_WORDS  if w  in lower)

    exclamation_count = text.count("!")
    question_count    = text.count("?")
    caps_ratio        = sum(1 for c in text if c.isupper()) / max(len(text), 1)
    word_count        = len(text.split())
    avg_word_len      = sum(len(w) for w in text.split()) / max(word_count, 1)

    has_ssn_request      = int(bool(re.search(r"social\s+security|ssn|\bss#", lower)))
    has_credit_card      = int(bool(re.search(r"credit\s+card|card\s+number|cvv|debit\s+card", lower)))
    has_bank_request     = int(bool(re.search(r"bank\s+account|routing\s+number|wire\s+transfer", lower)))
    has_dollar_amount    = int(bool(re.search(r"\$[\d,]+", text)))
    has_bitcoin          = int(bool(re.search(r"bitcoin|btc|crypto|wallet", lower)))
    has_suspension_threat = int(bool(re.search(r"suspend|terminat|clos|delet|block|lock", lower)))

    return np.array([
        url_count, has_url, has_suspicious_tld, has_ip_url, url_has_digits,
        phish_hits, safe_hits, urgency_count, exclamation_count, question_count,
        caps_ratio, word_count, avg_word_len,
        has_ssn_request, has_credit_card, has_bank_request,
        has_dollar_amount, has_bitcoin, has_suspension_threat,
    ], dtype=float)


def extract_features_dict(text: str) -> dict:
    """Return features as a labelled dict (human-readable)."""
    vec    = extract_features(text)
    result = {name: round(float(val), 4) for name, val in zip(FEATURE_NAMES, vec)}
    lower  = text.lower()
    result["detected_urls"]        = URL_PATTERN.findall(text)
    result["phish_keywords_found"] = [kw for kw in PHISH_KEYWORDS if kw in lower]
    result["urgency_words_found"]  = [w  for w  in URGENCY_WORDS  if w  in lower]
    return result
