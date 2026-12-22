"""Local-only consent and contact boundaries. Never infer consent from a substring."""

import re
import unicodedata


def normalize(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    return " ".join(normalized.split()).strip(" .!?।,")


def affirmative(text: str) -> bool:
    # Do not strip question marks, extra clauses, numbers or arbitrary punctuation.
    raw = unicodedata.normalize("NFKC", text).casefold().strip()
    value = " ".join(raw.rstrip(".!।").replace(",", " ").split())
    return bool(
        re.fullmatch(
            r"yes(?: please| confirm| correct| (?:that is|that's) correct| go ahead)?|confirm|"
            r"(?:ji )?haa?n(?: ji| sahi hai| kar (?:do|dijiye))?|"
            r"(?:th[ei]+k|tik) hai kar (?:do|dijiye)|"
            r"(?:जी )?हा[ँं](?: जी| सही है| कर दीजिए)?|पुष्टि|"
            r"ஆம்(?: சரி)?|சரி|உறுதி|aama+m?(?: seri| sari)?",
            value,
        )
    )


# Scope modifiers to clauses so a separate direct STOP still takes precedence.
_REPORTED = re.compile(
    r"\b(?:said|told|says?|quoted?|example|translate|bola|kaha|asked|means?)\b|कहा|சொன்னார்"
)
_NEGATED = re.compile(
    r"(?:don't|dont|do not|never|not to)(?: want to)? (?:stop|unsubscribe)|"
    r"(?:stop|unsubscribe) (?:mat|nahi)|बंद मत|நிறுத்த வேண்டாம்"
)
_CHANNEL = (
    r"(?:calls?|calling|phone|contact(?:ing)?|messag(?:e[sd]?|ing)|"
    r"mesag(?:e[sd]?|ing)|msgs?|texts?|texting|sms|whatsapp|updates?|"
    r"notifications?|emails?|ping(?:ing)?|reach(?:ing)? out)"
)
_BLOCK = re.compile(
    rf"\b(?:stop|quit|cease|avoid|don't|dont|do not|never|no more|do n't|do not want|don't want)"
    rf" (?:ever |any |any more |to receive |receiving |"
    rf"sending (?:me )?|send (?:me )?|all |these )*{_CHANNEL}\b|"
    rf"\b{_CHANNEL} (?:me )?no more\b|\bunsubscribe\b|"
    r"\bstop (?:bhejna band|sending$|all communication|reaching out)\b|"
    r"\b(?:no more|stop|do not send) (?:any )?(?:communication|mails?)\b|"
    r"\b(?:phone|fone) (?:mat|na) (?:kar|kij)\w*\b|"
    rf"\b(?!phone\b)(?:{_CHANNEL}|sampark|sandesh) (?:mujhe )?"
    r"(?:(?:karna |bhejna )?(?:mat|band|bnd|nahin? (?:bhej|kar)\w*)|"
    r"na (?:kar|bhej)\w*)\b|"
    r"(?:फ़ोन|फोन) (?:मत|न) (?:कर|की)|"
    r"(?:मैसेज|मेसेज|मैसेज़|संदेश|कॉल|संपर्क|सम्पर्क|मैसेजेस) (?:करना |भेजना )?"
    r"(?:बंद|मत|नहीं चाहिए|न (?:भेज|कर))|"
    r"(?:அழைக்கா|(?:செய்தி|மெசேஜ்) அனுப்பா|தொடர்புகொள்ளா)தீர்(?:கள்)?|"
    r"(?:தொடர்பு கொள்ள|அழைக்க|(?:குறுஞ்செய்தி|செய்தி|மெசேஜ்) அனுப்ப) வேண்டாம்|"
    rf"\b(?:{_CHANNEL}|thodarbu) (?:panna|anuppa|seiyya)(?:th(?:a|ee|e)\w*| ve+n[ad]+\w*)"
)


def clauses(text: str):
    raw = normalize(text)
    raw = re.sub(r'["“][^"”]*["”]', " ", raw)
    return re.split(r"[,;.!?।]+|\b(?:but|and)\b", raw)


def wants_stop(text: str) -> bool:
    for part in clauses(text):
        value = " ".join(part.split())
        if _REPORTED.search(value) or _NEGATED.search(value):
            continue
        if re.fullmatch(
            r"(?:(?:please|pls|plz|kindly) )?(?:stop|நிறுத்து|बस बंद करो)(?: please| now| pls)?",
            value,
        ):
            return True
        if _BLOCK.search(value):
            return True
    return False


def wrong_recipient(text: str) -> bool:
    return any(
        not _REPORTED.search(part)
        and not re.search(r"\b(?:not (?:a |the )?wrong|if|is this)\b", part)
        and re.search(
            r"\b(?:wrong (?:number|person|recipient|customer)|not my (?:phone )?number|"
            r"mera number nahin?|galat (?:number|aadmi)|wrong num)\b|गलत (?:नंबर|नम्बर|व्यक्ति)|"
            r"தவறான (?:எண்|நபர்)",
            part,
        )
        for part in clauses(text)
    )
