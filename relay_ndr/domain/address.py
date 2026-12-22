"""Collect explicitly labeled address components without sending them to a model."""

import re

from relay_ndr.domain.chat import RESTRICTED, normalize

PIN = re.compile(r"[1-9][0-9]{5}")
_PIN_FIELD = re.compile(r"^(?:(?:pincode|pin|पिनकोड|பின்கோடு)\s*[:\-]?\s*)?([0-9]{1,9})$", re.I)
_LANDMARK_PREFIX = re.compile(r"^(?:near|landmark)\s*[:\-]?\s+", re.I)
_LANDMARK_SUFFIX = re.compile(r"\s+(?:ke paas|के पास|அருகில்)$", re.I)


def valid_address_text(value: str, *, house: bool = False) -> bool:
    return (
        3 <= len(value) <= 180
        and value.isprintable()
        and not RESTRICTED.search(normalize(value))
        and not re.search(r"@|://|[<>]|(?<!\d)\d{10,}(?!\d)", value)
        and any(c.isalpha() for c in value)
        and (not house or any(c.isdigit() for c in value))
    )


def bundled_address(text: str) -> dict[str, str]:
    """Accept comma-separated house line, landmark and labeled or bare pincode."""
    fields = [part.strip() for part in text.strip().rstrip(".।").rsplit(",", 2)]
    if len(fields) != 3:
        return {}
    line, landmark, pin = fields
    # Split off the request sentence or an explicit address label.
    line = re.split(r"[.!?।]\s+|(?:full\s+)?address:\s*", line, flags=re.I)[-1].strip()
    line = re.sub(r"^(?:it is|it.s)\s+", "", line, flags=re.I)
    landmark = _LANDMARK_SUFFIX.sub("", _LANDMARK_PREFIX.sub("", landmark))
    match = _PIN_FIELD.fullmatch(pin)
    if match and valid_address_text(line, house=True) and valid_address_text(landmark):
        return {"line": line, "landmark": landmark, "pin": match[1]}
    return {}


def pincode_reply(text: str) -> str | None:
    """Accept a single standalone pin with an optional short correction phrase."""
    match = re.fullmatch(
        r"(?:(?:sorry|माफ़ कीजिए|माफ कीजिए|மன்னிக்கவும்)[,\s]+)?"
        r"(?:it is\s+)?([0-9]{1,9})(?:\s+(?:hai|है))?[.।]?",
        text.strip(),
        re.I,
    )
    return match[1] if match else None


_COMPONENT = re.compile(
    r"\b(?:address|landmark|house(?: number)?|pin ?code|street|pata|ghar|flat)\b|"
    r"पता|पिनकोड|मकान|गली|முகவரி|பின்கோடு|வீட்டு"
)
_ERROR = re.compile(
    r"\b(?:wrong|incorrect|typo|galat|glt|thappu|tappu|change|fix|correct|update|"
    r"correction|badlo)\b|गलत|सही नहीं|बदल|தவற|மாற்ற"
)


def address_issue(clean: str) -> bool:
    if not (_COMPONENT.search(clean) and _ERROR.search(clean)):
        return False
    return not re.search(
        r"\b(?:not wrong|is correct|isn't wrong|don't|dont|not|mat|stop|"
        r"said|asked|if|maybe|ignore|nahi)\b|मत |வேண்டாம்",
        clean,
    )


_LABELS = {
    "pin": r"pin(?: ?code)?|पिनकोड|பின்கோடு",
    "line": r"house|street|line|address|पता|முகவரி",
    "landmark": r"landmark|near|पहचान|அடையாளம்",
}


def correction(text: str) -> tuple[str, str] | None:
    """A single explicitly labelled replacement, validated by the normal field collector."""
    if _ERROR.search(normalize(text)) and not re.search(r"[:=]", text):
        return None
    for field, label in _LABELS.items():
        match = re.fullmatch(
            rf"(?:new )?(?:{label})(?:\s*[:=-]\s*| is | should be )([^,;]+)", text.strip(), re.I
        )
        if match:
            return field, match[1].strip()
    return None


def disputed_field(text: str) -> str | None:
    """Identify which part of an existing draft the customer has disputed."""
    clean = normalize(text)
    if not address_issue(clean):
        return None
    for field in ("pin", "landmark", "line"):
        if re.search(rf"(?<!\w)(?:{_LABELS[field]})(?!\w)", clean):
            return field
    return None
