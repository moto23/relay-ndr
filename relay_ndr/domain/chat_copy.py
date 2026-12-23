"""Reviewed application copy in English, Hindi, Hinglish and Tamil, respectively."""

from relay_ndr.domain.chat import Language

LANGS = ("en", "hi", "hinglish", "ta")
COPY = {
    "timing_paused": (
        "Take your time. Ask me to repeat the slot when you're ready.",
        "समय लीजिए। तैयार होने पर स्लॉट दोबारा पूछें।",
        "Aaram se. Jab ready hon, slot dobara poochhein.",
        "நேரம் எடுத்துக்கொள்ளுங்கள். தயாரானதும் நேரத்தை மீண்டும் கேளுங்கள்.",
    ),
    "pending_cancelled": (
        "I stopped the pending request. I haven't applied your new request. "
        "The delivery desk will review it.",
        "लंबित अनुरोध रोक दिया है। नया अनुरोध लागू नहीं किया है। डिलीवरी टीम इसकी समीक्षा करेगी।",
        "Pending request rok di hai. Nayi request apply nahi hui. Delivery team review karegi.",
        "நிலுவையில் இருந்த கோரிக்கையை நிறுத்திவிட்டேன். புதிய கோரிக்கையைச் செயல்படுத்தவில்லை. "
        "விநியோகக் குழு அதைப் பரிசீலிக்கும்.",
    ),
    "dispute": (
        "I've noted your correction. The earlier change was verified. "
        "I've left it in place for the delivery desk to review.",
        "आपकी आपत्ति दर्ज की है। पहले से सत्यापित बदलाव को बदला नहीं है। डिलीवरी टीम इसकी जाँच करेगी।",
        "Baat note kar li hai. Pehla verified change abhi wahi hai. Delivery team check karegi.",
        "உங்கள் திருத்தத்தைக் குறித்துள்ளேன். உறுதியான முந்தைய மாற்றத்தை மாற்றவில்லை. விநியோகக் குழு சரிபார்க்கும்.",
    ),
    "write_review": (
        "I've noted your message. I couldn't verify the requested change. "
        "I've referred it to the delivery desk for review.",
        "आपका संदेश मिला। बदलाव की पुष्टि नहीं हो सकी। मामला डिलीवरी टीम को जाँच के लिए भेजा है।",
        "Message mil gaya. Change verify nahi hua. Delivery team ko review ke liye bheja hai.",
        "உங்கள் செய்தி கிடைத்தது. மாற்றத்தை உறுதிப்படுத்த முடியவில்லை. "
        "விநியோகக் குழுவின் ஆய்வுக்கு அனுப்பியுள்ளேன்.",
    ),
    "pending_conflict": (
        "The earlier request may already have reached the carrier. "
        "I haven't applied your new request. The delivery desk will review it.",
        "पहला अनुरोध कैरियर तक पहुँच चुका हो सकता है। नया अनुरोध लागू नहीं किया है। "
        "डिलीवरी टीम इसकी समीक्षा करेगी।",
        "Pehli request carrier tak pahunch chuki ho sakti hai. Nayi request apply nahi hui. "
        "Delivery team review karegi.",
        "முந்தைய கோரிக்கை விநியோக நிறுவனத்தை அடைந்திருக்கலாம். புதிய கோரிக்கையைச் செயல்படுத்தவில்லை. "
        "விநியோகக் குழு அதைப் பரிசீலிக்கும்.",
    ),
    "return_paused": (
        "No return requested. If you want to decline delivery, please request a return.",
        "वापसी का अनुरोध नहीं भेजा गया। डिलीवरी नहीं चाहिए तो वापसी के लिए कहें।",
        "Return request nahi bheji. Delivery nahi chahiye toh return ke liye boliye.",
        "திருப்பி அனுப்பக் கோரவில்லை. வேண்டாம் என்றால் திருப்பி அனுப்பச் சொல்லுங்கள்.",
    ),
    "clarify_delivery": (
        "Sorry for the confusion. Do you need help with the delivery time, address or payment?",
        "माफ़ कीजिए। समय, पता या भुगतान में से किस बारे में मदद चाहिए?",
        "Sorry, delivery ka time, address ya payment mein kis cheez mein madad chahiye?",
        "மன்னிக்கவும். நேரம், முகவரி அல்லது பணம் செலுத்துவதில் எதில் உதவி வேண்டும்?",
    ),
    "address_paused": (
        "No change sent. Which address detail should we check again?",
        "बदलाव नहीं भेजा गया है। पते का कौन सा हिस्सा फिर से जाँचें?",
        "Koi change nahi bheja. Address ka kaunsa hissa dobara check karein?",
        "மாற்றம் அனுப்பப்படவில்லை. முகவரியில் எதை மீண்டும் சரிபார்க்க வேண்டும்?",
    ),
    "payment_clarify": (
        "No change sent. To switch from cash, please ask to pay online.",
        "बदलाव नहीं भेजा है। नकद की जगह ऑनलाइन भुगतान चाहिए तो साफ़ लिखें।",
        "Koi change nahi bheja. Cash ki jagah online payment chahiye toh bataiye.",
        "மாற்றம் அனுப்பப்படவில்லை. இணையத்தில் பணம் செலுத்த விரும்பினால் தெரிவிக்கவும்.",
    ),
    "payment_review": (
        "I can’t verify that payment here. Please check with support before paying again.",
        "भुगतान की पुष्टि यहाँ नहीं हो सकती। दोबारा भुगतान से पहले सहायता टीम से जाँच करें।",
        "Payment yahan verify nahi kar sakta. Dobara pay karne se pehle support se poochhein.",
        "இங்கே பணத்தைச் சரிபார்க்க முடியாது. மீண்டும் செலுத்தும் முன் உதவிக் குழுவிடம் கேளுங்கள்.",
    ),
    "payment_help": (
        "You can ask about switching from cash to online payment. Never share a PIN or OTP.",
        "आप नकद से ऑनलाइन भुगतान में बदलाव के लिए पूछ सकते हैं। पिन या ओटीपी कभी न बताएँ।",
        "Cash se online payment par switch karne ke liye pooch sakte hain. PIN ya OTP na dein.",
        "பணத்திற்குப் பதிலாக இணையக் கட்டணம் பற்றி கேட்கலாம். PIN அல்லது OTP பகிர வேண்டாம்.",
    ),
    "alternative": (
        "Sunday is unavailable. Would this date work instead?",
        "रविवार उपलब्ध नहीं है। क्या यह तारीख ठीक रहेगी?",
        "Sunday available nahi hai. Kya ye date theek hai?",
        "ஞாயிறு கிடைக்காது. இந்தத் தேதி சரியா?",
    ),
    "status": (
        "I can’t verify an arrival time here. Which day and time slot would work for delivery?",
        "आने का सही समय पता नहीं है। किस दिन और समय डिलीवरी चाहिए?",
        "Exact arrival time pata nahi hai. Kis din aur slot mein delivery chahiye?",
        "வரும் நேரத்தை உறுதி செய்ய முடியாது. எந்த நாள், நேரம் வசதியாக இருக்கும்?",
    ),
    "choice": (
        "Which should we handle first, the address, delivery time, payment or return?",
        "पहले क्या बदलना है, पता, डिलीवरी का समय, भुगतान या वापसी?",
        "Pehle kya karein, address, delivery time, payment ya return?",
        "முதலில் முகவரி, விநியோக நேரம், கட்டணம் அல்லது திருப்பி அனுப்புதல் எதைத் தேர்வு செய்வீர்கள்?",
    ),
    "pin_unavailable": (
        "I couldn't check that pincode. No address change was sent. A person will review it.",
        "पिनकोड की जाँच नहीं हो सकी। पता बदलने का अनुरोध नहीं भेजा है। टीम इसकी जाँच करेगी।",
        "Pincode check nahi ho saka. Address change nahi bheja hai. Team check karegi.",
        "அஞ்சல் குறியீட்டைச் சரிபார்க்க முடியவில்லை. முகவரி மாற்றம் அனுப்பப்படவில்லை. குழு சரிபார்க்கும்.",
    ),
    "pin_unserviceable": (
        "We cannot deliver to that pincode. Please send a different pincode.",
        "उस पिनकोड पर डिलीवरी नहीं हो सकती। कृपया दूसरा पिनकोड भेजें।",
        "Us pincode par delivery nahi ho sakti. Kripya doosra pincode bhejein.",
        "அந்த அஞ்சல் குறியீட்டிற்கு விநியோகம் இல்லை. வேறு அஞ்சல் குறியீட்டை அனுப்புங்கள்.",
    ),
    "verified": (
        "The delivery system has verified your requested change.",
        "डिलीवरी सिस्टम ने आपके अनुरोधित बदलाव की पुष्टि की है।",
        "Delivery system ne aapke requested change ko verify kiya hai.",
        "நீங்கள் கோரிய மாற்றத்தை விநியோக அமைப்பு சரிபார்த்துள்ளது.",
    ),
    "CUSTOMER_NOT_REACHABLE": (
        "We couldn't reach you for delivery. When can we try again?",
        "डिलीवरी के समय आपसे संपर्क नहीं हुआ। दोबारा कब आएँ?",
        "Delivery ke waqt aapse contact nahi hua. Dobara kab aayein?",
        "விநியோகத்தின்போது உங்களைத் தொடர்புகொள்ள முடியவில்லை. மீண்டும் எப்போது வரலாம்?",
    ),
    "FUTURE_DELIVERY_REQUESTED": (
        "You asked for a later delivery. Which day and slot suit you?",
        "आपने बाद में डिलीवरी माँगी थी। कौन सा दिन और समय ठीक रहेगा?",
        "Aapne baad mein delivery maangi thi. Kaunsa din aur slot theek hai?",
        "பிறகு வரச் சொன்னீர்கள். எந்த நாள், எந்த நேரம் வசதியாக இருக்கும்?",
    ),
    "ADDRESS_ISSUE": (
        "We couldn't locate the delivery address. Can you help correct it?",
        "डिलीवरी का पता नहीं मिला। क्या आप सही पता बताएँगे?",
        "Delivery ka pata nahi mila. Sahi address batayenge?",
        "விநியோக முகவரியைக் கண்டுபிடிக்க முடியவில்லை. சரியான முகவரியைத் தர முடியுமா?",
    ),
    "COD_NOT_READY": (
        "Cash was unavailable at delivery. How would you like to proceed?",
        "डिलीवरी के समय नकद उपलब्ध नहीं था। अब आप क्या करना चाहेंगे?",
        "Delivery ke waqt cash ready nahi tha. Aap kya karna chahenge?",
        "விநியோகத்தின்போது பணம் தயாராக இல்லை. அடுத்து என்ன செய்ய விரும்புகிறீர்கள்?",
    ),
    "CUSTOMER_REFUSED": (
        "The delivery was declined. Do you still want this order?",
        "डिलीवरी लेने से मना किया गया था। क्या आपको अभी भी यह ऑर्डर चाहिए?",
        "Delivery lene se mana hua tha. Kya aapko ab bhi order chahiye?",
        "விநியோகம் மறுக்கப்பட்டது. இந்த ஆர்டர் இன்னும் வேண்டுமா?",
    ),
    "warm": ("Hello!", "नमस्ते!", "Namaste!", "வணக்கம்!"),
    "formal": ("Delivery support.", "डिलीवरी सहायता।", "Delivery sahayata.", "விநியோக உதவி."),
    "operator_review": (
        "I’m reviewing the delivery issue. Is there anything else I should know?",
        "मैं डिलीवरी की समस्या देख रहा हूँ। क्या आप कुछ और बताना चाहेंगे?",
        "Main delivery issue check kar raha hoon. Kya aap kuch aur batana chahenge?",
        "விநியோகச் சிக்கலைப் பார்க்கிறேன். வேறு ஏதாவது தெரிவிக்க விரும்புகிறீர்களா?",
    ),
    "operator_prepaid": (
        "Would you like to switch from cash on delivery to online payment?",
        "क्या आप डिलीवरी पर नकद की जगह ऑनलाइन भुगतान करना चाहते हैं?",
        "Kya aap cash on delivery ki jagah online payment karna chahenge?",
        "பொருளைப் பெறும்போது பணம் செலுத்துவதற்குப் பதிலாக இணையத்தில் செலுத்த விரும்புகிறீர்களா?",
    ),
    "help": (
        "For this shipment, ask about delivery time, address, payment or return. "
        "Say “human” for the desk or STOP to end messages.",
        "समय, पता, भुगतान या वापसी के बारे में बताइए। टीम से बात करने के लिए “इंसान से बात” "
        "और संदेश बंद करने के लिए STOP लिखें।",
        "Time, address, payment ya return ke baare mein batayein. "
        "Team ke liye “agent” ya messages band karne ke liye STOP likhein.",
        "நேரம், முகவரி, கட்டணம் அல்லது திருப்பி அனுப்புதல் பற்றி கேளுங்கள். "
        "உதவிக்கு “ஒருவரிடம் பேச வேண்டும்”, செய்திகளை நிறுத்த STOP என எழுதுங்கள்.",
    ),
    "slot": (
        "Please give a day and a morning, afternoon or evening slot, "
        "today through three days ahead, "
        "excluding Sunday.",
        "आज से तीन दिन आगे तक, रविवार को छोड़कर, दिन और सुबह, दोपहर या शाम बताएँ।",
        "Aaj se teen din aage tak, Sunday chhodkar, din aur subah, dopahar ya shaam batayein.",
        "இன்று முதல் மூன்று நாட்களுக்குள் ஞாயிறு தவிர ஒரு நாளையும் காலை, மதியம் அல்லது மாலை நேரத்தையும் சொல்லுங்கள்.",
    ),
    "line": (
        "Please send your house number and street together.",
        "मकान नंबर और सड़क का नाम साथ में भेजें।",
        "House number aur street saath mein bhejein.",
        "வீட்டு எண்ணையும் தெருப் பெயரையும் சேர்த்து அனுப்புங்கள்.",
    ),
    "landmark": (
        "What nearby landmark will help the courier?",
        "पास का कोई पहचान-चिह्न बताएँ।",
        "Paas ka landmark batayein.",
        "அருகிலுள்ள அடையாள இடத்தைச் சொல்லுங்கள்.",
    ),
    "pin": (
        "Please enter the six-digit delivery pincode.",
        "छह अंकों का डिलीवरी पिनकोड भेजें।",
        "Chhah digit ka delivery pincode bhejein.",
        "ஆறு இலக்க அஞ்சல் குறியீட்டை அனுப்புங்கள்.",
    ),
    "reattempt": (
        "Request another delivery",
        "दोबारा डिलीवरी माँगें",
        "Dobara delivery ki request",
        "மீண்டும் விநியோகம் கோரவும்",
    ),
    "correct_address": (
        "Use this delivery address",
        "यह डिलीवरी पता इस्तेमाल करें",
        "Ye delivery address use karein",
        "இந்த விநியோக முகவரியைப் பயன்படுத்தவும்",
    ),
    "prepaid": (
        "Request a switch to online payment",
        "ऑनलाइन भुगतान का अनुरोध करें",
        "Online payment par switch ki request",
        "ஆன்லைன் கட்டணத்திற்கு மாற்றக் கோரவும்",
    ),
    "return_to_origin": (
        "Decline this delivery and request its return",
        "डिलीवरी अस्वीकार कर वापसी का अनुरोध करें",
        "Delivery mana karke return ki request",
        "விநியோகத்தை மறுத்து திருப்பி அனுப்பக் கோரவும்",
    ),
    "confirm": (
        "Please reply yes to confirm or no to change.",
        "पुष्टि के लिए हाँ या बदलाव के लिए नहीं लिखें।",
        "Confirm karne ke liye haan, badalne ke liye nahi likhein.",
        "உறுதிப்படுத்த ஆம் அல்லது மாற்ற இல்லை என்று பதிலளிக்கவும்.",
    ),
    "queued": (
        "Your request has been recorded and is awaiting verification.",
        "आपका अनुरोध दर्ज है। सत्यापन बाकी है।",
        "Request darj hai. Verification abhi baaki hai.",
        "உங்கள் கோரிக்கை பதிவாகியுள்ளது. சரிபார்ப்பு நிலுவையில் உள்ளது.",
    ),
    "handoff": (
        "The delivery desk will need to review this.",
        "इसकी समीक्षा डिलीवरी टीम करेगी।",
        "Iski jaanch delivery team karegi.",
        "விநியோகக் குழு இதைப் பரிசீலிக்க வேண்டும்.",
    ),
    "promise": (
        "I cannot offer refunds, discounts or free delivery. "
        "Would you like to reschedule or return the parcel?",
        "मैं रिफंड, छूट या मुफ़्त डिलीवरी नहीं दे सकता। क्या आप दोबारा डिलीवरी या पार्सल वापसी चाहते हैं?",
        "Main refund, discount ya free delivery offer nahi kar sakta. "
        "Kya aap delivery reschedule karna ya parcel wapas bhejna chahte hain?",
        "பணத்தைத் திருப்பித் தரவோ தள்ளுபடி அல்லது இலவச விநியோகம் வழங்கவோ முடியாது. "
        "வேறு நேரத்தில் விநியோகம் வேண்டுமா அல்லது பார்சலைத் திருப்ப வேண்டுமா?",
    ),
    "close": (
        "I’ll close this chat. You can contact delivery support if you need help.",
        "अब यह बातचीत समाप्त करते हैं। मदद के लिए डिलीवरी सहायता टीम से संपर्क करें।",
        "Ab yeh baat yahin khatam karte hain. Madad ke liye delivery support se sampark karein.",
        "இந்த உரையாடலை இத்துடன் முடிக்கிறேன். உதவிக்கு விநியோக ஆதரவு குழுவைத் தொடர்புகொள்ளுங்கள்.",
    ),
    "reminder": (
        "Do you still need help with this delivery?",
        "क्या आपको अभी भी इस डिलीवरी में मदद चाहिए?",
        "Kya is delivery mein ab bhi madad chahiye?",
        "இந்த விநியோகம் தொடர்பாக இன்னும் உதவி வேண்டுமா?",
    ),
    "morning": ("morning", "सुबह", "subah", "காலை"),
    "afternoon": ("afternoon", "दोपहर", "dopahar", "மதியம்"),
    "evening": ("evening", "शाम", "shaam", "மாலை"),
}


def say(key: str, language: Language) -> str:
    return COPY[key][LANGS.index(language)]
