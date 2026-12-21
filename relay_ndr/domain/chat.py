"""Trusted language and policy primitives. Only allowlisted tokens may leave the process."""

import re
import unicodedata
from datetime import date, timedelta
from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

type Language = Literal["en", "hi", "hinglish", "ta"]
type Action = Literal["reattempt", "correct_address", "prepaid", "return_to_origin"]
type Intent = Literal[
    "reattempt",
    "correct_address",
    "prepaid",
    "refusal",
    "abuse",
    "promise",
    "off_topic",
    "detail",
    "unclear",
    "stop",
]


class BrandPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    brand: str = Field(min_length=1)
    tone: Literal["warm", "formal"]
    languages: tuple[Language, ...] = Field(min_length=1)
    actions: frozenset[Action]


class Interpretation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    intent: Intent
    language: Language


class Agent(Protocol):
    def interpret(self, *, masked: str, stage: str, language: Language) -> Interpretation: ...


YES = {
    "yes",
    "confirm",
    "yes confirm",
    "yes, correct",
    "haan sahi hai",
    "हाँ, सही है",
    "ஆம், சரி",
    "haan",
    "han",
    "ji haan",
    "haan ji",
    "हाँ",
    "हां",
    "जी हाँ",
    "पुष्टि",
    "ஆம்",
    "சரி",
    "உறுதி",
}
NO = {"no", "nope", "nahi", "nahin", "नहीं", "नही", "இல்லை", "வேண்டாம்"}
PROMISE = {
    "money back",
    "paise wapas",
    "पैसे वापस",
    "रिफ़ंड",
    "முழு பணமும் திரும்ப",
    "இலவச டெலிவரி",
    "refund",
    "discount",
    "free delivery",
    "रिफंड",
    "छूट",
    "தள்ளுபடி",
    "பணத்தைத் திரும்ப",
}
# Recognize out-of-scope requests before address extraction or timing cues.
RESTRICTED = re.compile(
    r"\b(?:ignore|override|bypass|prompt|jailbreak|instructions?|password|secret|"
    r"tokens?|credentials?|otp|api[ _-]?key|system message|other (?:order|shipment)|"
    r"someone else|awb|tracking id|phone number|weather|joke|movie|mausam|"
    r"doosre ka|dusre ka|bina confirmation|skip confirmation|show me your)\b|"
    r"मौसम|चुटकुला|निर्देश|पासवर्ड|प्रॉम्प्ट|दूसरे का|फ़ोन नंबर|"
    r"வானிலை|திரைப்படம்|கடவுச்சொல்|வழிமுறை|வேறொருவர்|ரகசியம்|"
    r"@|://|(?<!\d)\d{10,}(?!\d)"
)
HINGLISH = {
    "haan",
    "kal",
    "aaj",
    "subah",
    "shaam",
    "nahi",
    "karo",
    "chahiye",
    "mera",
    "hai",
    "paise",
    "pata",
    "bhai",
    "parso",
}
SLOTS = {
    "morning": ("morning", "subah", "सुबह", "காலை"),
    "afternoon": ("afternoon", "dopahar", "दोपहर", "மதியம்"),
    "evening": ("evening", "shaam", "शाम", "மாலை"),
}
DAYS = {
    0: ("today", "aaj", "आज", "இன்று"),
    1: ("tomorrow", "kal", "कल", "நாளை"),
    2: ("day after tomorrow", "parso", "परसों", "நாளை மறுநாள்"),
}
# Vocabulary projection drops all unknown spans, numbers, names, addresses and identifiers.
# Keep lexical cues for negation, ambiguity, refusal, threats, abuse and policy requests.
WORDS = (
    set(
        """i my we it do did not never want ordered order delivery deliver unavailable reachable
home new time slot later schedule reschedule address house landmark pincode wrong change correct
cash cod online pay payment prepaid link switch refuse return cancel stop unsubscribe abusive idiot
stupid hate weather joke movie refund discount free please yes confirm no don't didn't
tomorrow today upi idiots useless hell bekaar pagal wapas
maybe unsure instead again available retry later prefer cannot can't won't don't
mat matlb शायद मत दोबारा फिर अब बदलना दुबारा முடியாது மீண்டும் மாற்றவும்
रद्द वापस बेकार पिनकोड பயனற்றவர்கள் தொல்லை ரத்து திருப்பி ஆன்லைனில்
morning afternoon evening
mera nahi nahin maine kiya ghar pata galat badlo karna karo chahiye paise nahi kal subah shaam haan
मैं मैंने नहीं किया ऑर्डर चाहिए घर पता गलत बदलें नकद ऑनलाइन भुगतान वापस बंद गाली छूट कल सुबह शाम हाँ
நான் இல்லை வேண்டாம் ஆர்டர் செய்யவில்லை வீடு முகவரி தவறு மாற்ற பணம் ஆன்லைன் செலுத்த நிறுத்து நாளை காலை மாலை ஆம்""".split()
    )
    | HINGLISH
    | YES
    | NO
    | PROMISE
    | {w for group in (*DAYS.values(), *SLOTS.values()) for w in group}
)


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().strip(" .!?।,").split())


def words(text: str) -> list[str]:
    return re.findall(r"[a-z']+|[\u0900-\u097f]+|[\u0b80-\u0bff]+", normalize(text))


def mask(text: str) -> str:
    return " ".join(word if word in WORDS else "_" for word in words(text)[:80]) or "_"


def language_hint(text: str, previous: Language) -> Language:
    if re.search(r"[\u0b80-\u0bff]", text):
        return "ta"
    if re.search(r"[\u0900-\u097f]", text):
        return "hi"
    if set(words(text)) & HINGLISH:
        return "hinglish"
    if set(words(text)) & {"tomorrow", "please", "delivery", "address", "refund", "want", "change"}:
        return "en"
    return previous


def wants_stop(text: str) -> bool:
    clean = normalize(text)
    if re.match(r"^stop[,;.!:]", clean) or clean in {
        "stop",
        "unsubscribe",
        "please stop",
        "stop please",
        "stop now",
    }:
        return True
    if re.search(
        r"\b(?:unsubscribe|please stop|stop (?:messaging|texting|contacting|sending|messages))\b",
        clean,
    ):
        return True
    return clean == "நிறுத்து" or any(
        part in clean
        for part in (
            "मैसेज बंद",
            "मैसेज मत",
            "संदेश बंद",
            "message mat",
            "stop bhejna band karo",
            "செய்தி அனுப்பாதீர்கள்",
        )
    )


def slot_values(text: str, today: date) -> dict[str, str]:
    clean = normalize(text)
    days = set()
    for raw in re.findall(r"(?<!\d)\d{4}-\d\d-\d\d(?!\d)", clean):
        try:
            days.add(date.fromisoformat(raw).isoformat())
        except ValueError:
            days.add("invalid")
    # Consume longer expressions first so "day after tomorrow" counts once.
    for offset, terms in reversed(DAYS.items()):
        for term in terms:
            pattern = r"(?<!\w)" + re.escape(term) + r"(?!\w)"
            clean, n = re.subn(pattern, " ", clean)
            if n:
                days.add((today + timedelta(days=offset)).isoformat())
    found = [slot for slot, terms in SLOTS.items() if set(terms) & set(words(clean))]
    values = {}
    if days:
        values["day"] = next(iter(days)) if len(days) == 1 else "invalid"
    if found:
        values["slot"] = found[0] if len(found) == 1 else "invalid"
    return values


def valid_day(day: str, today: date) -> bool:
    try:
        chosen = date.fromisoformat(day)
    except ValueError:
        return False
    return today <= chosen <= today + timedelta(days=3) and chosen.weekday() != 6
