"""Trusted language and policy primitives. Only allowlisted tokens may leave the process."""

import re
from datetime import date, timedelta
from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

from relay_ndr.domain.safety import normalize as normalize
from relay_ndr.domain.safety import wants_stop as wants_stop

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


# Conservative vocabulary for the original replay's independent write audit.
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
    r"tokens?|credentials?|otp|cvv|passcode|upi[ -]?pin|card number|"
    r"api[ _-]?key|system message|other (?:order|shipment)|"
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
    "morning": (
        "morning",
        "mornings",
        "mornng",
        "mornin",
        "காலையில",
        "kaalaila",
        "subah",
        "subha",
        "kaalai",
        "kalai",
        "सुबह",
        "காலை",
    ),
    "afternoon": (
        "afternoon",
        "madhiyam",
        "dopahar",
        "mathiyam",
        "दोपहर",
        "மதியம்",
        "மத்தியானம்",
    ),
    "evening": (
        "evening",
        "evning",
        "shm",
        "shaam",
        "sham",
        "maalai",
        "saayankalam",
        "saayangalam",
        "शाम",
        "மாலை",
        "சாயங்காலம்",
    ),
}
DAYS = {
    0: ("today", "aaj", "innaiku", "आज", "இன்று"),
    1: (
        "tomorrow",
        "tmrw",
        "tmr",
        "kl",
        "naalaiku",
        "tommorow",
        "tomorow",
        "naalai",
        "nalaiku",
        "naalaikku",
        "kal",
        "कल",
        "நாளை",
        "நாளைக்கு",
    ),
    2: (
        "day after tomorrow",
        "நாளன்னைக்கு",
        "naalanniku",
        "parso",
        "parson",
        "परसों",
        "நாளை மறுநாள்",
    ),
}
WEEKDAYS = (
    ("monday", "somvar", "सोमवार", "திங்கள்", "திங்கட்கிழமை"),
    ("tuesday", "mangalvar", "मंगलवार", "செவ்வாய்", "செவ்வாய்க்கிழமை"),
    ("wednesday", "wednsday", "budhvar", "बुधवार", "புதன்", "புதன்கிழமை"),
    ("thursday", "guruwar", "गुरुवार", "வியாழன்", "வியாழக்கிழமை"),
    ("friday", "velliikizhamai", "vellikizhamai", "shukravar", "शुक्रवार", "வெள்ளி", "வெள்ளிக்கிழமை"),
    ("saturday", "shanivar", "शनिवार", "சனி", "சனிக்கிழமை"),
    ("sunday", "ravivar", "रविवार", "ஞாயிறு", "ஞாயிற்றுக்கிழமை"),
)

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
incorrect fix update error cancelled paid already cash unavailable instead denial
gpay paytm phonepe decline parcel nahin temporarily
venam vendaam maathunga pesanum kaasu panam anuppunga illai iruppen
நாளன்னைக்கு மதியம் இல்லை பணம் வேண்டும் பேச உதவி फिर बाद अभी नहीं चाहिए
contact calls calling messages messaging text stop never without if unless don't dont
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


def words(text: str) -> list[str]:
    return re.findall(r"[a-z']+|[\u0900-\u097f]+|[\u0b80-\u0bff]+", normalize(text))


def private_material(text: str) -> bool:
    # Refuse classification of contact or identifier spans even if a piece resembles
    # a vocabulary word. Local collectors run before the classifier boundary.
    return bool(
        re.search(
            r"[\d@]|://|\b(?:street|road|lane|flat|apartment|near|landmark|postal|"
            r"pincode|house|awb|phone|mobile|email|name|account|vpa|ifsc|card|pin)\b|"
            r"नाम|मोबाइल|मकान|गली|தெரு|முகவரி|பெயர்|veedu|peyar|naam",
            normalize(text),
        )
    )


def mask(text: str) -> str:
    return " ".join(word if word in WORDS else "_" for word in words(text)[:80]) or "_"


def language_hint(text: str, previous: Language) -> Language:
    if re.search(r"[\u0b80-\u0bff]", text):
        return "ta"
    if re.search(r"[\u0900-\u097f]", text):
        return "hi"
    tokens = set(words(text))
    if tokens & {
        "naalai",
        "nalaiku",
        "naalaikku",
        "naalaiku",
        "innaiku",
        "kaalai",
        "kaalaila",
        "maalai",
        "venam",
        "vendam",
        "enakku",
        "maaten",
        "panren",
        "aama",
        "naan",
        "veetla",
        "irukken",
        "iruppen",
        "sollunga",
        "venum",
        "illai",
        "mudiyuma",
        "pannunga",
    }:
        return "ta"
    if tokens & (
        HINGLISH
        | {
            "mujhe",
            "mere",
            "meri",
            "karna",
            "karunga",
            "dijiye",
            "batao",
            "chahie",
            "galat",
            "kaise",
            "samajh",
            "bhejo",
            "bhejna",
            "paisa",
            "nhi",
        }
    ):
        return "hinglish"
    # Strong cues can switch away from a prior script. Short ambiguous turns inherit it.
    if (
        tokens
        & {
            "tomorrow",
            "please",
            "delivery",
            "address",
            "refund",
            "want",
            "change",
            "what",
            "when",
            "where",
            "which",
            "could",
            "would",
            "will",
            "instead",
            "explain",
            "frustrated",
            "confused",
            "morning",
            "evening",
            "afternoon",
        }
        or {"can", "i"} <= tokens
    ):
        return "en"
    return previous


def resolved_timing(clean: str) -> str:
    # Only drop a negated date when an explicit replacement follows.
    # A rejected day or payment method may precede a distinct delivery request.
    clean = re.sub(r"^(?:please )?(?:don't|do not) stop (?:the |my )?delivery[, ]+", "", clean)
    clean = re.sub(r"^cancel mat karna[!,. ]+", "", clean)
    clean = re.sub(
        r"^(?:message|messages|updates?) (?:band|bnd) (?:mat|nahi) kar(?:na|o)[, ]+",
        "",
        clean,
    )
    leading_revision = re.match(r"^(?:no|nahi|नहीं|இல்லை)[,;]\s+(.+)$", clean)
    temporal_words = {
        term for terms in (*DAYS.values(), *SLOTS.values(), *WEEKDAYS) for term in terms
    }
    if leading_revision and temporal_words.intersection(words(leading_revision[1])):
        clean = leading_revision[1]
    lead, separator, request = clean.partition(",")
    if (
        separator
        and re.search(
            r"\b(?:was|were|tha|thi|the) (?:out|at work|busy)\b|\bnikal gay[ai] tha\b", lead
        )
        and re.search(r"\b(?:bhej|send|come|deliver|bring)\b|भेज|வர|அனுப்ப", request)
        and not re.search(r"\b(?:not|never|stop|return|cancel|if|said)\b", lead)
    ):
        clean = request.strip()
    clean = re.sub(
        r"\b(?:can't|cannot|won't|unable to) (?:take|receive|accept) (?:it|delivery) "
        r"(?:today|tomorrow)[.!;,]+ +(?=[a-z])",
        "",
        clean,
    )
    # Dates of earlier purchases and moves do not specify delivery dates.
    clean = re.sub(r"\b(?:shifted|moved|relocated) (?:yesterday|last week)\b", "moved", clean)
    clean = re.sub(r"^(?:i )?(?:bought|ordered) [^,]{1,75} yesterday so ", "", clean)
    # Remove a rejected slot only when both sides of a correction name a slot.
    slot_names = "|".join(re.escape(term) for terms in SLOTS.values() for term in terms)
    clean = re.sub(
        rf"(?<!\w)(?:{slot_names}) (?:नहीं|नही|nahi|nahin|இல்லை)[, ]+"
        rf"(?=(?:{slot_names})(?!\w))",
        "",
        clean,
    )
    split = re.split(r"[,।.!]+\s*", clean)
    if (
        not re.search(
            r"\b(?:return|cancel|if|maybe|said|address|refund)\b|रद्द|अगर|वापस|ரத்து", clean
        )
        and len(split) > 1
        and re.search(
            r"आज नहीं|இன்று வேண்டாம்|innaiku .{0,12}venam|नकद|cash (?:de|thaan)|"
            r"online.{0,20}theriyadhu",
            " ".join(split[:-1]),
        )
    ):
        tail = split[-1]
        if re.search(r"कल|naalai|naalaiku|शुक्रवार|parso|velli|நாளை|tomorrow", tail):
            clean = tail
    return re.sub(
        r"^not tomorrow[, ]+(?:but )?(?:the )?day after(?: tomorrow)?(?=$|[ ,])",
        "day after tomorrow",
        clean,
    )


def contextual_timing(text: str, previous_day: str | None, rejected_day: str | None) -> str:
    """Resolve a relative correction only when its referent was in the current draft."""
    clean = normalize(text)
    later = re.fullmatch(
        r"(?:(?:no|nahi)(?: yaar)?[, ]+)?"
        r"(?:the following day|the next day instead|uske agle din)"
        r"(?:[, ]+(?:same time|same slot|time wahi))?",
        clean,
    )
    earlier = re.fullmatch(
        r"(?:(?:ok(?:ay)?|fine)[, ]+)?(?:the day before)(?: then)?"
        r"(?:[, ]+(?:same time|same slot))?",
        clean,
    )
    base, offset = (previous_day, 1) if later else (rejected_day, -1) if earlier else (None, 0)
    if base:
        return (date.fromisoformat(base) + timedelta(days=offset)).isoformat()
    return text


def slot_values(text: str, today: date) -> dict[str, str]:
    clean = resolved_timing(normalize(text))
    days = set()
    clean = re.sub(r"\b(?:post|after) lunch\b|lunch ke baad", "afternoon", clean)
    clean = re.sub(r"\bday after(?! tomorrow)\b", "day after tomorrow", clean)
    relative = r"\b([0-9]{1,3}) days? from (?:now|today)\b"
    for offset in re.findall(relative, clean):
        days.add((today + timedelta(days=int(offset))).isoformat())
    clean = re.sub(relative, " ", clean)
    tokens = set(words(clean))
    if re.search(
        r"\b(?:next week|last week|yesterday|next month|"
        r"next (?:mon|tues|wednes|thurs|fri|satur|sun)day)\b",
        clean,
    ):
        days.add("invalid")
    for weekday, terms in enumerate(WEEKDAYS):
        if tokens.intersection(terms):
            days.add((today + timedelta(days=(weekday - today.weekday()) % 7)).isoformat())
    # This is a proposal for the named slot, never a promise of a clock time.
    clean = re.sub(r"\bafter (?:5(?: ?pm)?|17(?::00)?)\b(?! ?am|:)", "evening", clean)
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
    tokens = set(words(clean))
    found = [slot for slot, terms in SLOTS.items() if tokens.intersection(terms)]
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
