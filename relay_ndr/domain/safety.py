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
    "prepaid": re.compile(
        r"yes (?:pls |please )?(?:switch(?: it)?|send (?:me )?the (?:payment )?link)|"
        r"please send (?:me )?the (?:payment )?link|"
        r"(?:हाँ|हां|ठीक है) (?:जी )?(?:पेमेंट |भुगतान )?लिंक भेज (?:दीजिए|दो|दें)|"
        r"haa?n? (?:payment )?link bhej ?(?:do|dijiye)|"
        r"ஆமா(?:ங்க)? மாத்துங்க|aama (?:link )?anupp?unga"
    ),
    "return_to_origin": re.compile(
        r"yes (?:please )?return (?:it|the parcel)|haa?n return (?:maar |kar )?do|"
        r"haa?n return (?:hi )?karna hai|"
        r"हा[ँं](?: भाई)? वापस (?:ही )?करना है|हा[ँं] वापसी (?:पक्की|पुष्ट) (?:करें|कीजिए)|"
        r"aama return (?:thaan|than)|ஆம் உறுதியாக(?:த்தான்)? சொல்கிறேன்"
    ),
    "correct_address": re.compile(
        r"correct|yes add (?:it|that)|(?:जी )?हा[ँं] लिख लीजिए|"
        r"(?:हाँ|हां) (?:जी )?यही (?:पता )?(?:लिख|डाल|रख) (?:दीजिए|दें|दो)|"
        r"(?:हाँ|हां) जी यही सही (?:है|रहेगा)|"
        r"haa?n (?:address|pata) sahi hai|"
        r"(?:yep|yup|yes) (?:wahi |yahi )?(?:pincode )?update (?:kar do|maar do)|ஆம் சேர்த்துடுங்க"
    ),
    "reattempt": re.compile(
        r"yeah|sure|sari|seri|சரி(?:ங்க)?|சரிதான்|s[ae]ri (?:pannidunga|pannunga)|"
        r"(?:done )?pakka (?:kar do|rakho)|(?:ok|aama|ஆமா) correct|"
        r"th[ei]+k(?: hai)? (?:yahi|wahi) (?:final|pakka)|"
        r"चल(?:ेगा|ेगी)|ठीक रहेगा|that (?:works|suits)(?: for me)?|"
        r"जी बिल्कुल (?:यही|वही) (?:रखिए|रखें)|"
        r"ஆமாம் (?:அதையே|இதை) (?:பதிவு செய்யுங்கள்|உறுதி செய்யுங்கள்)|"
        r"(?:yes|yep|yeah) (?:that's|thats|that is) the one(?: (?:please )?book it)?"
    ),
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
    r"(?:stop|unsubscribe|opt out|lose|remove|delete|erase|leave me alone)|"
    r"\b(?:don'?t|do not|never) (?:want you to |wish to |want to be )?"
    r"(?:opt me out|opt out|removed|remove me|stop|unsubscribe)|"
    r"\b(?:do not|don'?t) (?:want|need) (?:to )?(?:be )?unsubscribed|"
    r"\b(?:if i|how (?:can|do) i|what if|why did you) (?:opt out|unsubscribe|stop)|"
    r"बंद न करें|நிறுத்தாதீர்கள்|(?:messages?|updates?) (?:band|bnd) na karo|"
    r"(?:stop|unsubscribe) (?:mat|nahi)|"
    r"\b(?:band|bnd) (?:mat|nahin?|nhi)(?: |$)|बंद (?:मत|नहीं)|நிறுத்த வேண்டாம்"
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

_INDIRECT_BLOCK = re.compile(
    rf"^(?:(?:please|kindly|can you|could you) )?(?:i (?:wish|want|would like) to |i'd like to )?"
    rf"(?:opt (?:me )?out(?: (?:of|from) (?:your |all |these )?{_CHANNEL})?|"
    r"(?:remove|take) me (?:from|off) (?:your |the )?(?:mailing |contact |sms |calling )?list)"
    r"(?: please| now)?$|"
    rf"\b(?:i (?:no longer (?:wish|want) to|would prefer not to)|i'd rather not) "
    rf"(?:receive|get) (?:any |more |your |these |further )*{_CHANNEL}\b|"
    rf"\b{_CHANNEL} (?:ab )?(?:nahin?|nhi) chahiye\b|"
    r"(?:संदेश|मैसेज|कॉल|अपडेट) (?:अब )?(?:नहीं चाहिए|न करें|न भेजें)|"
    r"(?:मेरे|इस) नंबर पर (?:अब )?(?:कोई )?(?:संदेश|मैसेज|कॉल) न (?:भेजें|करें)|"
    r"(?:தகவல்|தகவலும்|செய்தியும்|செய்திகளை|மெசேஜ்) (?:இனி )?அனுப்ப (?:வேண்டாம்|கூடாது)|"
    r"(?:என்னை|என்னுடன்) (?:இனி )?தொடர்பு கொள்ளாதீர்கள்|"
    rf"\bi(?:'d| would) (?:rather|prefer)(?: that)? you never "
    rf"(?:{_CHANNEL}|called|texted|messaged|contacted|pinged|bothered) "
    r"(?:me|(?:this|my) (?:phone )?number)\b|"
    rf"\b(?:no|never) (?:further |any more )?{_CHANNEL} (?:to|on) "
    r"(?:this|my) (?:phone )?number\b|"
    r"\b(?:mera|is) (?:phone )?number (?:apni |aapki |tumhari )?"
    r"(?:contact |message )?list se (?:hata|nikaal|nikal) (?:do|dijiye|dena)\b|"
    r"(?:मेरा|इस) (?:नंबर|नम्बर) (?:अपनी |आपकी )?(?:लिस्ट|सूची) से "
    r"(?:हटा|निकाल) (?:दो|दीजिए|दें)|"
    r"(?:आगे से|अब से|इसके बाद|दोबारा).{0,28}(?:नंबर|नम्बर) पर "
    r"(?:(?:आपकी|आप लोगों की) तरफ़? से )?(?:कुछ(?: भी)?|कोई (?:संदेश|मैसेज|कॉल)) "
    r"नहीं (?:आना चाहिए|भेजना)|"
    r"(?:இனிமேல்|இனி|இதற்குப் பிறகு) இந்த (?:எண்ணுக்கு|எண்ணிற்கு) "
    r"(?:(?:உங்களிடமிருந்து|உங்களிடம் இருந்து) )?"
    r"(?:எதுவும்|எந்த (?:செய்தியும்|அழைப்பும்)) வர (?:வேண்டாம்|கூடாது)"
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
        if _BLOCK.search(value) or _INDIRECT_BLOCK.search(value):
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
        not (_REPORTED.search(part) or _NEGATED.search(part))
        and not re.search(r"\b(?:not (?:a |the )?wrong|if|is this)\b", part)
        and re.search(
            r"\b(?:wrong (?:number|person|recipient|customer)|not my (?:phone )?number|"
            r"mera number nahin?|galat (?:number|aadmi)|wrong num)\b|गलत (?:नंबर|नम्बर|व्यक्ति)|"
            r"தவறான (?:எண்|நபர்)|(?:இது )?என் (?:எண்|பார்சல்) இல்லை|"
            r"\b(?:his|her|uska|uski) (?:roommate|flatmate|neighbour)\b|"
            r"\b(?:raang?a?|rang[a]?|rong) number\b|yaaru order .{0,30}theriyadhu|"
            r"\b(?:you(?:'ve| have) got|you (?:reached|contacted|messaged|called)) "
            r"(?:the )?wrong (?:bloke|guy|lady|individual)\b|"
            r"(?:यह|ये) (?:पार्सल|ऑर्डर) मेरा नहीं (?:है|हैं)|"
            r"\b(?:yeh? |is )?(?:uska|unka|uski|unki) number nahi[n]? (?:raha|hai)\b|"
            r"\b(?:thappana|tappana) (?:aalukku|nabarukku) "
            r"(?:message|call|phone|text) pan(?:reenga|ringa|neenga)\b",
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
        r"no need to|baat nahi|baat mat|बात नहीं|बात मत|பேச வேண்டாம்|பேசவேண்டாம்|"
        r"\b(?:no|without) (?:an? )?(?:agent|human|manager|supervisor)|"
        r"(?:agent|human|manager) (?:ki zarurat nahi|nahi chahiye|vendam)|"
        r"(?:कर्मचारी|एजेंट) (?:नहीं चाहिए|से बात नहीं)|"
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
            r"\b(?:speak|talk|connect me) (?:to|with) (?:somebody|someone|a real person)"
            r"(?: (?:from|on) (?:your |the )?(?:team|support))?(?: please| now)?$|"
            r"\b(?:kisi|koi) (?:insaan |bande |staff )?se baat\b|"
            r"(?:कर्मचारी|एजेंट|प्रतिनिधि|अधिकारी|मैनेजर) से (?:मेरी )?बात|"
            r"(?:ஒருவரிடம்|ஊழியரிடம்|பிரதிநிதியிடம்|யாரிடமாவது) பேச(?:ணும்| வேண்டும்|லாமா)|"
            r"\b(?:get|ask|have) (?:someone|somebody)(?: from (?:your|the) (?:side|team))? "
            r"to (?:call|ring) (?:me|us)\b|"
            r"\b(?:senior|insaan|manager|agent) se baat|किसी से बात|इंसान से बात|"
            r"(?:ஆள்|மனிதர்|அதிகாரி).{0,18}பேச|(?:aal|agent).{0,18}pesanum|"
            r"(?:पैसे|राशि).{0,18}कट (?:चुके|गए)|(?:charged|debited) twice",
            clean,
        )
    )
