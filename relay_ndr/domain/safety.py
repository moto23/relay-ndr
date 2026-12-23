"""Local-only consent and contact boundaries. Never infer consent from a substring."""

import re
import unicodedata


def normalize(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    return " ".join(normalized.split()).strip(" .!?।,")


def affirmative(text: str, action: str | None = None) -> bool:
    # Do not strip question marks, extra clauses, numbers or arbitrary punctuation.
    raw = unicodedata.normalize("NFKC", text).casefold().strip()
    value = " ".join(raw.rstrip(".!।").replace(",", " ").split())
    if action and action in _ACTION_CONFIRM and _ACTION_CONFIRM[action].fullmatch(value):
        return True
    return bool(
        re.fullmatch(
            r"(?:yes|yep)(?: please| pls| confirm| sahi| correct| "
            r"(?:that is|that's|thats) (?:correct|right)| go ahead)?|"
            r"(?:ok )?confirm|(?:ya )?go ahead|haa(?:n)? (?:done|sahi|confirm)|"
            r"(?:ji )?haa?n(?: ji| sahi hai| kar (?:do|dijiye))?|"
            r"(?:th[ei]+k|tik) hai kar (?:do|dijiye)|"
            r"(?:जी )?हा[ँं](?: ?जी)?(?: सही है| कर (?:दो|दीजिए)| ठीक है| पक्का)?|पुष्टि|"
            r"ஆம்(?: சரி)?|ஆமா(?: ஓகே)?|சரி(?:ங்க)? அதுதான்|உறுதி|"
            r"aama+m?(?: s[ea]ri(?:nga)?)?",
            value,
        )
    )


# Only accept a disposition-specific affirmation for that same proposed action.
_ACTION_CONFIRM = {
    "prepaid": re.compile(r"yes (?:pls |please )?switch(?: it)?|ஆமா(?:ங்க)? மாத்துங்க"),
    "return_to_origin": re.compile(
        r"yes (?:please )?return (?:it|the parcel)|haa?n return (?:maar |kar )?do|"
        r"हा[ँं](?: भाई)? वापस (?:ही )?करना है|aama return (?:thaan|than)"
    ),
    "correct_address": re.compile(
        r"correct|yes add (?:it|that)|(?:जी )?हा[ँं] लिख लीजिए|ஆம் சேர்த்துடுங்க"
    ),
    "reattempt": re.compile(r"yeah|sure|sari|seri|சரி(?:ங்க)?"),
}


def acknowledgement(text: str) -> bool:
    """Neutral whole turns may repeat timing, but cannot approve any operation."""
    return bool(re.fullmatch(r"ok(?:ay)?|(?:th[ei]+k|tik) hai|ठीक है", normalize(text)))


# Scope modifiers to clauses so a separate direct STOP still takes precedence.
_REPORTED = re.compile(
    r"\b(?:said|told|says?|quoted?|example|translate|bola|kaha|asked|means?|sonna(?:an|nga))\b"
    r"|कहा|बोला|சொன்ன(?:ார்|ான்|ாள்)"
)
# Remove only a direct reminder addressed to us. Keep third-party recipients and
# negated speech intact for the reported-speech check below.
_SELF_REPORT = re.compile(
    r"^(?:(?:please|honestly|look|listen) )?(?:"
    r"i(?:'ve| have)? (?:already |just )?(?:told you|said|asked(?: you)?(?= for | to ))"
    r"(?: before| earlier)?(?: that)?(?: to)?|"
    r"mai?ne (?:aapko |tumhe )?(?:pehle (?:hi )?)?(?:bola|kaha)(?: tha)?|"
    r"मैंने (?:आपको |तुमसे )?(?:पहले (?:ही )?)?(?:कहा|बोला)(?: था)?|"
    r"naan (?:already )?sonn?en|நான் (?:ஏற்கனவே )?சொன்னேன்"
    r")(?:\s+|$)"
)
_NEGATED = re.compile(
    r"\b(?:didn't|didnt|did not|never) (?:ask|tell|say|request)\b|"
    r"(?:don't|dont|do not|never|not to)(?: want to)? "
    r"(?:stop|unsubscribe|lose|remove|delete|erase|leave me alone)|"
    r"(?:stop|unsubscribe) (?:mat|nahi)|बंद मत|நிறுத்த வேண்டாம்"
)
_CHANNEL = (
    r"(?:calls?|calling|phone|contact(?:ing)?|messagg?(?:e[sd]?|ing)|"
    r"mesag(?:e[sd]?|ing)|msgs?|texts?|texting|sms|whatsapp|updates?|"
    r"notifications?|emails?|ping(?:ing)?|reach(?:ing)? out)"
)
_BLOCK = re.compile(
    rf"\b(?:stop|quit|cease|avoid|don't|dont|do not|never|no more|do n't|do not want|don't want)"
    rf" (?:ever |any |any more |to receive |receiving |"
    rf"sending (?:me )?|send (?:me )?|all |these )*{_CHANNEL}\b|"
    rf"\b{_CHANNEL} (?:me )?no more\b|\bunsubscribe\b|"
    r"\b(?:leave me alone|(?:stop|quit) (?:bothering|disturbing|harassing) me)\b|"
    r"(?:मुझे|mujhe) (?:अकेला छोड़|परेशान मत कर)|"
    r"என்னை (?:தொந்தரவு செய்ய வேண்டாம்|தனியாக விடு)|"
    r"\b(?:mujhe (?:akela chhod|pareshan mat kar)|ennai thondaravu panna venam)\w*|"
    r"\b(?:lose|remove|delete|erase) (?:my|this) (?:phone )?number\b|"
    rf"\bnot (?:one|a single) more {_CHANNEL}\b|"
    r"(?:नंबर|नम्बर) (?:पर|पे) (?:कुछ भी |कुछ )?मत भेज|"
    r"(?:மெசேஜ|செய்தி|அழைப்பு)\S* (?:வரக்கூடாது|வேண்டாம்)|"
    rf"\b{_CHANNEL} (?:panna|anuppa)a?d[h]?(?:ee|i)nga\b|"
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
    # A quoted instruction is actionable only when the speaker owns the whole request.
    direct = _SELF_REPORT.match(raw)
    quoted = re.fullmatch(r"""["“'‘](.+)["”'’]""", raw[direct.end() :]) if direct else None
    if quoted:
        raw = quoted[1]
    else:
        raw = re.sub(r"""["“][^"”]*["”]|(?<!\w)['‘][^'’]*['’](?!\w)""", " ", raw)
    # Keep an attribution with its following clause ("the driver said, ...").
    raw = re.sub(r"(\b(?:said|asked|says|bola|kaha|sonnen)\b|कहा|बोला|சொன்னார்)[:,]\s*", r"\1 ", raw)
    for part in re.split(r"[,;.!?।]+|\b(?:but|and)\b", raw):
        yield _SELF_REPORT.sub("", " ".join(part.split()))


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
    clean = normalize(text)
    if not _REPORTED.search(clean) and re.search(
        r"(?:नंबर|नम्बर).{0,20}(?:पहले|पुराना).{0,10}किसी और|"
        r"(?:number|sim) (?:used to belong to|previously belonged to) someone else",
        clean,
    ):
        return True
    return any(
        not _REPORTED.search(part)
        and not re.search(r"\b(?:not (?:a |the )?wrong|if|is this)\b", part)
        and re.search(
            r"\b(?:wrong (?:number|person|recipient|customer)|not my (?:phone )?number|"
            r"mera number nahin?|galat (?:number|aadmi)|wrong num)\b|गलत (?:नंबर|नम्बर|व्यक्ति)|"
            r"தவறான (?:எண்|நபர்)|(?:இது )?என் (?:எண்|பார்சல்) இல்லை|"
            r"\b(?:his|her|uska|uski) (?:roommate|flatmate|neighbour)\b|"
            r"\b(?:raang?a?|rang[a]?|rong) number\b|yaaru order .{0,30}theriyadhu",
            part,
        )
        for part in clauses(text)
    )


def needs_human(clean: str) -> bool:
    """A direct handoff or a disputed debit requires a person, even during a proposal."""
    return any(_human_request(part) for part in clauses(clean))


def _human_request(clean: str) -> bool:
    if _REPORTED.search(clean) or re.search(
        r"\b(?:don't|dont|do not|never) (?:need|want|call|connect|transfer|speak|talk|ask)|"
        r"\b(?:not|didn't|didnt) (?:ask|asking|request|requesting|to connect)\b|"
        r"no need to|baat nahi|बात नहीं|பேச வேண்டாம்|"
        r"\b(?:don't|dont|do not|never) (?:put|route|send|escalate)|"
        r"\b(?:agent|manager|supervisor) (?:called|spoke|came|visited|left)\b",
        clean,
    ):
        return False
    support = (
        r"(?:cust(?:o?mer)? (?:care|support|service)|कस्टमर (?:केयर|सपोर्ट)|"
        r"வாடிக்கையாளர் சேவை|கஸ்டமர் கேர்)"
    )
    if re.search(support, clean) and re.search(
        r"\b(?:conn?ect|transfer|speak|talk|put me through|need|want|baat|pesanum)\b|"
        r"बात|जोड़|பேச",
        clean,
    ):
        return True
    if re.search(
        r"\b(?:my|the|our|your) (?:delivery )?(?:agent|manager|supervisor) "
        r"(?:is|was|has|will|did|hasn't|didn't)\b",
        clean,
    ):
        return False
    return bool(
        re.search(
            r"\b(?:human|agent|supervisor|manager|representative|real person)\b|"
            r"\b(?:speak to|talk to|need|connect me to) a person\b|"
            r"\b(?:senior|insaan|manager|agent) se baat|किसी से बात|इंसान से बात|"
            r"(?:ஆள்|மனிதர்|அதிகாரி).{0,18}பேச|(?:aal|agent).{0,18}pesanum|"
            r"(?:पैसे|राशि).{0,18}कट (?:चुके|गए)|(?:charged|debited) twice",
            clean,
        )
    )
