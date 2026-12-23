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


_REPLACEMENT = re.compile(
    r"^(?:(?:(?:my|the|current|old) )*add?ress (?:is |was )?(?:wrong|incorrect)|"
    r"(?:mera )?pata galat(?: hai)?|(?:मेरा )?पता गलत(?: है)?|முகவரி தவறு)\s*[,;]\s*",
    re.I,
)
_NEW_LINE = re.compile(
    r"^(?:(?:the )?(?:new|correct|updated) (?:address|one)(?: is| should be|(?=\s*[:=-]))|"
    r"naya pata(?: hai)?|नया पता(?: है)?|புதிய முகவரி)(?:\s*[:=-]\s*|\s+)",
    re.I,
)


def bundled_address(text: str) -> dict[str, str]:
    """Accept comma-separated house line, landmark and labeled or bare pincode."""
    fields = [part.strip() for part in text.strip().rstrip(".।").rsplit(",", 2)]
    if len(fields) != 3:
        return {}
    line, landmark, pin = fields
    # Split off the request sentence or an explicit address label.
    line = re.split(r"[.!?।]\s+|(?:full\s+)?address:\s*", line, flags=re.I)[-1].strip()
    line = _NEW_LINE.sub("", _REPLACEMENT.sub("", line))
    line = re.sub(r"^(?:it is|it['’]s)\s+", "", line, flags=re.I)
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
    r"\b(?:address|adress|addres|landmark|house(?: number)?|pin ?code|street|pata|ghar|flat)\b|"
    r"पता|पिनकोड|मकान|गली|முகவரி|பின்கோடு|வீட்டு"
)
_ERROR = re.compile(
    r"\b(?:wrong|incorrect|typo|galat|glt|thappu|tappu|change|fix|correct|update|"
    r"correction|badlo)\b|गलत|सही नहीं|बदल|தவற|மாற்ற"
)


def address_issue(clean: str) -> bool:
    if re.search(
        r"\b(?:moved|shifted|relocated|new address|pudhu address|veedu maathi\w*|"
        r"office ka address)\b",
        clean,
    ) and not re.search(r"\b(?:not|don't|didn't|never)\b", clean):
        return True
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


def existing_fields(address: dict[str, str] | None) -> dict[str, str]:
    """Only complete, validated carrier records can supply unchanged fields."""
    if not address:
        return {}
    if (
        valid_address_text(address.get("line", ""), house=True)
        and valid_address_text(address.get("landmark", ""))
        and PIN.fullmatch(address.get("pin", ""))
    ):
        return {k: address[k] for k in ("line", "landmark", "pin")}
    return {}


def partial_address(text: str, current: dict[str, str] | None) -> dict[str, str]:
    """Extract explicitly delimited edits. Never infer a missing component from a place name."""
    value = text.strip().rstrip(".।")
    if bundled_address(value):
        return {}  # Complete addresses use the ordinary multi-intent and policy checks.
    clean = normalize(value)
    if (
        not value.isprintable()
        or RESTRICTED.search(clean)
        or re.search(
            r"\b(?:cancel|refund|pay|return|don't|do not|maybe|said|if|password|otp)\b|"
            r"रद्द|भुगतान|வேண்டாம்|ரத்து",
            clean,
        )
    ):
        return {}
    base = existing_fields(current)
    # Explicit replacement of a unit, with an independently matched original unit.
    unit = re.fullmatch(
        r"(?:फ्लैट|मकान|flat|unit)(?: नंबर| number)? (\d{1,5}) "
        r"(?:नहीं|instead use),? (\d{1,5})(?: है)?",
        clean,
    )
    if unit and base and base["line"].startswith(unit[1] + " "):
        return {**base, "line": unit[2] + base["line"][len(unit[1]) :]}
    labelled = correction(value)
    if labelled and base:
        key, part = labelled
        if key == "pin":
            # Replace an invalid value with a missing field, never the old PIN.
            return {**base, "pin": part if PIN.fullmatch(part) else ""}
        if valid_address_text(part, house=key == "line"):
            return {**base, key: part}
    codes = re.findall(r"(?<!\d)[1-9]\d{5}(?!\d)", value)
    if len(codes) == 1 and base and re.search(r"pin ?code|पिनकोड|பின்கோடு", clean):
        if (
            codes[0] != base["pin"]
            and re.search(r"change|update|बदल|galat|wrong", clean)
            and not re.search(
                r"\d{6}.{0,12}(?:wrong|incorrect|galat|गलत)|\b(?:not|never|old|was)\b", clean
            )
            and "," not in value.replace(", " + codes[0], "")
        ):
            return {**base, "pin": codes[0]}
    # Landmark plus PIN supplied after the house and street.
    pair = re.fullmatch(
        r"(.+?),\s*(?:pin(?:code)?|पिन(?:कोड)?|பின்கோடு)\s*[: -]?\s*(\d{1,9})", value, re.I
    )
    if pair:
        note = re.sub(r"^(?:landmark(?: is)?|near|पास में|பக்கத்துல)\s+", "", pair[1], flags=re.I)
        if valid_address_text(note) and not re.search(r"\d", note):
            return {"landmark": note, "pin": pair[2]}
    # A location instruction is not authority to replace house or street.
    if re.search(r"\b(?:rider|driver|courier)\b|डिलीवरी वाले|விநியோக", clean) and re.search(
        r"\b(?:gate|behind|beside|opposite|near|peeche|paas)\b|सामने|पास|பக்க|கேட்", clean
    ):
        if valid_address_text(value) and not re.search(r"\d{5,}", value):
            return {**base, "landmark": value}
    tail = re.split(r"[।.!]\s+", value)[-1]
    if re.match(r"(?:मकान|எண்|house|door|flat)\s+\d", tail, re.I) and "," in tail:
        if valid_address_text(tail, house=True):
            return {"line": tail}
    # A positive unit followed by an explicitly rejected one.
    fix = re.fullmatch(r"(?:it'?s |new )?(\d+[/\-]\w+) not \d+[/\-]\w+(, .+)", tail, re.I)
    if fix and valid_address_text(fix[1] + fix[2], house=True):
        return {"line": fix[1] + fix[2]}
    return {}
