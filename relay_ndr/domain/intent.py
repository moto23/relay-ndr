"""Local evidence for disposition changes. No customer text leaves this module."""

import re

from relay_ndr.domain.chat import RESTRICTED, Intent, words

PAYMENT_CUES = {
    "online",
    "upi",
    "phonepe",
    "paytm",
    "gpay",
    "prepaid",
    "ऑनलाइन",
    "ஆன்லைன்",
    "ஆன்லைனில்",
}
REFUSAL_CUES = {"refuse", "cancel", "return", "wapas", "रद्द", "वापस", "திருப்பி", "ரத்து"}


# Match complete space-delimited terms. A Unicode regex word boundary can split
# a Devanagari or Tamil word at a combining mark.
def _terms(pattern: str) -> re.Pattern[str]:
    return re.compile(r"(?<!\S)(?:" + pattern + r")(?!\S)")


_INSULT = _terms(
    r"idiots?|abusive|go to hell|you (?:are |people are )?(?:useless|stupid)|"
    r"(?:tum|aap)(?: log)? (?:bekaar|bekar|pagal)|pagal ho|"
    r"(?:तुम|आप)(?: लोग)? (?:बेकार|पागल)|பயனற்றவர்கள்|நீங்கள் முட்டாள்கள்"
)
_REPORTED = _terms(
    r"said|called|quoted?|says|told|asked|example|means?|translate|reported|"
    r"bola|kaha|कहा|बोला|சொன்னார்|என்றார்"
)
_UNCERTAIN = _terms(
    r"unavailable|mudiyathu|matten|vendam|maybe|perhaps|might|unsure|why|when|how|"
    r"nhi|மாட்டேன்|"
    r"failed|broken|expired|unable|instead of|"
    r"without|if|unless|whether|not|no|never|don't|dont|didn't|"
    r"can't|cannot|won't|wouldn't|didnt|avoid|policy|status|already|paid|"
    r"nahi|nahin|mat|agar|shayad|नहीं|नही|मत|शायद|अगर|यदि|न|"
    r"இல்லை|வேண்டாம்|முடியாது|என்றால்|செய்யாதீர்கள்|அனுப்பாதீர்கள்|செலுத்திவிட்டேன்"
)
# A denial of ordering or wanting the parcel is itself refusal evidence.
# Remove only that span before looking for a *second* negation of the action.
_DENIAL = _terms(
    r"i (?:did not|didn't|didnt) order|never ordered|"
    r"(?:maine )?order (?:hi )?nahin? kiya|"
    r"ऑर्डर (?:ही )?नहीं (?:किया|दिया|किया था)|"
    r"ஆர்டர் செய்யவில்லை"
)
_UNWANTED = _terms(
    r"i (?:do not|don't|dont) want (?:it|this|the (?:parcel|package|order))|"
    r"nahin? chahiye|नहीं चाहिए|வேண்டாம்|"
    r"(?:எனக்கு )?(?:இந்தப் )?(?:பொருள்|பார்சல்|ஆர்டர்) (?:எனக்கு )?"
    r"(?:வேண்டவே வேண்டாம்|வேண்டாம்|தேவையில்லை)|"
    r"(?:yeh? |is |iss )?(?:order|parcel|package|wala) mat (?:lao|lana|bhejo)"
)
_RETURN = _terms(
    r"(?:return|cancel) (?:it|this|that|(?:(?:my|the) )?(?:order|shipment|parcel|package))|"
    r"return to (?:the )?sender|send (?:it|this|the parcel) back|"
    r"(?:i )?refuse (?:this |the )?(?:delivery|parcel|package|order)|"
    r"(?:cancel|wa?pa[sz]|vapi[sz]) "
    r"(?:kar (?:dijiye|dijie|dena)|kar ?do|karo|kijiye|bhej ?do|bhejo)|"
    r"(?:रद्द|वापस) (?:कर दीजिए|कर दीजिये|करें|करो|कर दो|कीजिए|कीजिये|भेजें|भेज दो|भेजिए)|"
    r"ரத்து (?:செய்யவும்|செய்யுங்கள்)|திருப்பி (?:அனுப்பவும்|அனுப்புங்கள்)"
)
_PAYMENT = _terms(
    r"pay (?:online|onlne|onlin|(?:by |via |using |with )?(?:upi|gpay|google pay|phonepe|paytm))|"
    r"(?:upi|gpay|phonepe|paytm) (?:se |la )?(?:pay|kar sak(?:ta|ti)|karo)|"
    r"(?:online|onlne|onlin|onlyn) pay|online payment|"
    r"(?:payment|upi) link|link (?:to pay|to settle (?:it|this|the amount))|"
    r"(?:want to|like to|can i|let me|please) prepay|pay in advance|"
    r"(?:pay|switch|change|convert) (?:my |this )?(?:cod )?(?:order )?to prepaid|"
    r"(?:online|upi) (?:se )?(?:paise (?:de du|bheju)|kar du|kar doon|payment karu)|"
    r"(?:ऑनलाइन|यूपीआई से) (?:पैसे (?:दे दूं|दे दूँ|भेज दूँ)|पे कर दूँ)|"
    r"(?:upi|யூபிஐ) (?:மூலம்|வழியாக) (?:பணம் )?(?:செலுத்தலாமா|கட்டலாமா|செலுத்துகிறேன்)|"
    r"(?:switch|convert)(?: it)? to prepaid|"
    r"ऑनलाइन भुगतान|ऑनलाइन पेमेंट|यूपीआई से भुगतान|"
    r"(?:फ़ोन|फोन|मोबाइल) से (?:ही )?(?:चुका|भुगतान कर|पैसे दे) (?:दूँ|दूं|सकता हूँ|सकती हूँ)|"
    r"(?:phone|mobile) (?:la|le) (?:pay|panam katta) (?:panna|pannalaama|mudiyuma)|"
    r"ஆன்லைனில் (?:பணம் )?(?:செலுத்தலாமா|செலுத்துகிறேன்|செலுத்த|கட்டலாமா|கட்டுகிறேன்)|ஆன்லைனில் பணம்"
)
_CIRCUMSTANCE = _terms(
    r"cash (?:nahin?|ni|nhi)(?: hai| h)?|cash illa|नकद नहीं|பணம் இல்லை|காசு இல்லை|"
    r"ரொக்கம் இல்லை|கேஷ் இல்லை|no cash|not have (?:any )?cash|"
    r"ghar (?:pe |par )?nahin? (?:tha|thi|the)|was not (?:at )?home|wasn't (?:at )?home"
)


# A complete refusal must target the parcel, not a time, return, fee or payment method.
_DECLINE = re.compile(
    r"(?:please )?(?:i (?:do not|don't|dont|no longer) want "
    r"(?:it|this|(?:the |this |my )?(?:parcel|order|package|delivery))|"
    r"i (?:won't|will not|wont|refuse to) (?:accept|take|receive) "
    r"(?:(?:this|the|my) )?(?:parcel|order|package|delivery)|"
    r"(?:mujhe )?(?:yeh? |mera )?(?:parcel|order|package) (?:nahin?|nhi) (?:chahiye|lena(?: hai)?)|"
    r"(?:मुझे )?(?:यह |ये )?(?:पार्सल|ऑर्डर|सामान) (?:नहीं लेना(?: है)?|लेना नहीं है)|"
    r"(?:naan )?(?:intha )?(?:parcel|order) (?:vaanga|vanga) ma+te+n|"
    r"(?:நான் )?(?:இந்த )?(?:பார்சல்|ஆர்டர்) வாங்க மாட்டேன்|"
    r"(?:मुझे )?(?:यह |ये )?(?:पार्सल|ऑर्डर|सामान) नहीं चाहिए|"
    r"मुझे (?:यह |ये )?(?:पार्सल|ऑर्डर|सामान) रखना (?:ही )?नहीं है|"
    r"(?:எனக்கு )?(?:இது|பார்சல்|ஆர்டர்) (?:தேவையில்லை|வேண்டாம்)|"
    r"(?:enakku )?(?:ithu|idhu|parcel|order) (?:venam|vendaam|vendam))(?: please)?"
)


def without_declined_perk(clean: str) -> str:
    # Ignore only a rejected perk, retaining any second request for policy review.
    return re.sub(
        r"^(?:i )?(?:don't|dont|do not) (?:want|need) (?:a |any )?"
        r"(?:refund|discount|free delivery)(?:,|[.])? (?:just |but )?(?=deliver|reschedule|send)",
        "",
        clean,
    )


def disposition(clean: str, timed: bool) -> Intent | None:
    """Return a proposal, a safe redirect, or None for other interpretation."""
    phrase = " ".join(words(clean.replace("’", "'").replace("।", " ")))
    tokens = set(phrase.split())
    # Strip only explicit COD replacement, never a cancellation of the order itself.
    switch = re.search(r"\bcod (?:cancel|hata) (?:karke|kar ke)\b", phrase)
    if switch and re.search(r"\b(?:upi|online|paytm) se (?:le|pay)", phrase):
        phrase = phrase[: switch.start()] + " pay online " + phrase[switch.end() :]
        tokens = set(phrase.split())
    if re.search(r"""["“”‘]|(?<!\w)'""", clean) and (
        _PAYMENT.search(phrase) or tokens & (REFUSAL_CUES | PAYMENT_CUES)
    ):
        return "unclear"
    if _DECLINE.fullmatch(clean):
        return "refusal"
    insult = _INSULT.search(phrase) or phrase == "stupid"
    denied = _DENIAL.search(phrase)
    unwanted = _UNWANTED.search(phrase)
    directive = _RETURN.search(phrase)
    if not (
        timed
        or _REPORTED.search(phrase)
        or _PAYMENT.search(phrase)
        or tokens
        & (PAYMENT_CUES | {"if", "maybe", "unless", "not", "never", "don't", "mat", "अगर", "मत"})
    ):
        if re.search(
            r"\b(?:it|this|one|parcel|package|order) (?:can|should|must) go back$|"
            r"\b(?:nahi|nahin) lena$|"
            r"वापस (?:ले जाओ|ले जाएँ)$|\b(?:parcel|order) venda+m\b.*\bthiruppi\b",
            phrase,
        ):
            return "refusal"
    returning = bool(tokens & REFUSAL_CUES or directive)
    payment = bool(tokens & PAYMENT_CUES or _PAYMENT.search(phrase))
    mobile = bool(
        re.search(
            r"\b(?:pay|do it) (?:on|using|with) (?:my )?(?:phone|mobile)\b|"
            r"मोबाइल से (?:ही )?भुगतान|\bupi (?:ல|la) (?:கட்டி|pay)",
            phrase,
        )
    )
    if "do it" in phrase and "cash" not in tokens:
        mobile = False
    if mobile and not (timed or returning or denied or unwanted or _REPORTED.search(phrase)):
        rest = re.sub(r"(?:dont|don't) have .{0,20}cash|छुट्टे पैसे नहीं|காசு இல்ல", " ", phrase)
        if not _UNCERTAIN.search(rest) and not re.search(
            r"paid|dont|can't|unable|ना |முடியாது", rest
        ):
            return "prepaid"
    if not (insult or denied or unwanted or returning or payment or timed):
        return None
    if _REPORTED.search(phrase) or re.search(r"""["“”‘]|(?<!\w)'""", clean):
        return "unclear"
    if insult:
        if tokens & {
            "not",
            "never",
            "isn't",
            "nahi",
            "नहीं",
            "இல்லை",
            "driver",
            "courier",
            "rider",
            "report",
            "behaviour",
        }:
            return "unclear"
        return "abuse"

    # Alternative dates belong to the slot collector, which can keep a
    # common time of day while asking which date the customer meant.
    if (returning or denied or payment) and tokens & {"or", "ya", "या", "அல்லது"}:
        return "unclear"
    if (payment and (returning or denied or unwanted)) or (
        timed and (returning or payment or denied)
    ):
        return "unclear"
    if returning or denied:
        # A refusal before a return verb can reinforce it. A negative
        # following that verb may be rejecting cancellation itself.
        remainder = _DENIAL.sub(" ", phrase)
        rejected = unwanted and (
            (directive and directive.start() >= unwanted.end())
            or set(phrase[unwanted.end() :].split()) & {"wapas", "वापस"}
        )
        if rejected:
            remainder = _UNWANTED.sub(" ", remainder, count=1)
        if _UNCERTAIN.search(remainder) or tokens & {
            "deliver",
            "reschedule",
            "address",
            "reattempt",
            "pickup",
            "subscription",
            "membership",
            "payment",
            "call",
        }:
            return "unclear"
        if directive or clean == "refuse" or denied or rejected:
            return "refusal"
        # An isolated denial or a mention of a return is not a request.
        return "unclear"

    if payment and tokens & {"charged", "receipt", "debited", "refund", "paid"}:
        return "unclear"
    request = _CIRCUMSTANCE.sub(" ", phrase)
    if (
        unwanted
        or _UNCERTAIN.search(request)
        or (payment and tokens & {"cancel", "address", "deliver", "reschedule"})
    ):
        return "unclear"
    if _PAYMENT.search(request) or clean in {"prepaid", "ऑनलाइन", "ஆன்லைன்"}:
        return "prepaid"
    return None


def repeat_request(clean: str) -> bool:
    """Only a whole, unqualified request to hear the proposal again."""
    return bool(
        re.fullmatch(
            r"ha+|ji|(?:please |can you |could you )?(?:repeat|say)"
            r"(?: that| it)?(?: again| please)?|"
            r"what (?:did you say|do you mean)|(?:phir se |dobara )(?:bolo|batao)|"
            r"(?:आप |तुम )?क्या (?:बोल|कह) रहे (?:हो|हैं)(?: जी)?|"
            r"(?:फिर से|दोबारा) (?:बताओ|बताइए|बोलिए)|மீண்டும் சொல்லுங்கள்|thirumba sollunga",
            clean,
        )
    )


def asks_to_pause(clean: str) -> bool:
    return bool(
        re.fullmatch(
            r"(?:please )?(?:hold on|hang on|one (?:moment|second|minute)|"
            r"give me (?:a|one) (?:moment|second|minute)|"
            r"ek (?:min|minute)(?: ruko)?|एक मिनट(?: रुकिए)?|"
            r"ஒரு நிமிடம்(?: பொறுங்கள்)?)(?: please)?",
            clean,
        )
    )


def information_request(clean: str, stage: str) -> str | None:
    """Route social turns and informational questions without proposing a change."""
    if clean in {
        "hi",
        "hello",
        "hey",
        "namaste",
        "नमस्ते",
        "வணக்கம்",
        "vanakkam",
        "ok",
        "okay",
        "theek hai",
        "thik hai",
        "ठीक है",
        "where is my order",
    }:
        return "help"
    if re.fullmatch(
        r"(?:when (?:will|can|does) (?:it|my (?:parcel|order)|the delivery) "
        r"(?:come|arrive|be delivered)|where is my (?:parcel|package)|"
        r"delivery (?:time|status)|kab (?:aayega|ayega)|कब आएगा|எப்போது வரும்)",
        clean,
    ):
        return "status"
    if re.search(r"^(?:hmm+|umm+|maybe|perhaps)(?: ok)?(?: whatever)?$|सोचकर|सोच के", clean):
        return "help"
    if re.fullmatch(
        r"(?:i(?: am|'m) (?:so |really )?)?(?:frustrated|confused|upset)|"
        r"(?:mujhe )?samajh nahi aaya|(?:मुझे )?समझ नहीं आया|புரியவில்லை|puriyala",
        clean,
    ):
        return "clarify_delivery"
    if stage == "confirm" and re.match(r"^(?:आप |तुम )?क्या (?:बोल|कह) रहे ", clean):
        # Speech fragments may include an apparent yes. Withdraw authority on extra clauses.
        return "clarify_delivery"
    if (
        stage == "open"
        and re.match(r"^(?:what (?:is|are)|who is|explain) ", clean)
        and not (
            set(words(clean))
            & (
                PAYMENT_CUES
                | REFUSAL_CUES
                | {
                    "address",
                    "delivery",
                    "order",
                    "parcel",
                    "shipment",
                    "time",
                    "slot",
                    "payment",
                    "cash",
                }
            )
        )
    ):
        return "help"
    if stage != "open" or RESTRICTED.search(clean):
        return None
    if re.search(
        r"\b(?:already paid|payment (?:was )?deducted|paid twice|debited|"
        r"pay kar diya|payment ho gaya)\b|भुगतान कर दिया|செலுத்திவிட்டேன்",
        clean,
    ):
        return "payment_review"
    if re.fullmatch(
        r"(?:i (?:have|have got) )?no cash(?: with me)?|cash nahin?(?: hai)?|"
        r"नकद नहीं है|காசு இல்லை|(?:how does|what is) (?:upi|online payment|paytm|gpay)(?: work)?",
        clean,
    ):
        return "payment_help"
    return None
