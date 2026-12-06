MESSAGES = {
    "IRRIGATE_NOW": {
        "en": "Soil is dry. Irrigate now.",
        "ta": "மண் வறண்டுள்ளது. இப்போது நீர்ப்பாசனம் செய்யவும்.",
        "hi": "मिट्टी सूखी है। अभी सिंचाई करें।",
    },
    "DELAY_IRRIGATION": {
        "en": "Rain expected soon. Delay irrigation.",
        "ta": "விரைவில் மழை எதிர்பார்க்கப்படுகிறது. நீர்ப்பாசனத்தை தாமதிக்கவும்.",
        "hi": "जल्द बारिश की संभावना है। सिंचाई रोकें।",
    },
    "OVER_IRRIGATION": {
        "en": "Soil is too wet. Stop irrigation.",
        "ta": "மண் அதிக ஈரமாக உள்ளது. நீர்ப்பாசனத்தை நிறுத்தவும்.",
        "hi": "मिट्टी बहुत गीली है। सिंचाई बंद करें।",
    },
    "HEAT_STRESS": {
        "en": "Heat-stress warning. Irrigate in the evening and consider mulching.",
        "ta": "வெப்ப அழுத்த எச்சரிக்கை. மாலையில் நீர்ப்பாசனம் செய்யவும்.",
        "hi": "गर्मी का तनाव। शाम को सिंचाई करें।",
    },
    "FLOOD_RISK": {
        "en": "Flood-risk alert. Check field drainage now.",
        "ta": "வெள்ள அபாய எச்சரிக்கை. வடிகால் வசதியை சரிபார்க்கவும்.",
        "hi": "बाढ़ का खतरा। खेत की जल निकासी जांचें।",
    },
    "DISEASE_FAVOURABLE": {
        "en": "Humid conditions favour disease. Inspect leaves.",
        "ta": "ஈரப்பதம் நோய் பரவ சாதகமானது. இலைகளை சோதிக்கவும்.",
        "hi": "नमी रोग के लिए अनुकूल है। पत्तियों की जांच करें।",
    },
        "OK": {
        "en": "All conditions normal.",
        "ta": "அனைத்தும் இயல்பாக உள்ளன.",
        "hi": "सब कुछ सामान्य है।",
    },
}

def to_text(code: str, lang: str = "en") -> str:
    return MESSAGES.get(code, {}).get(lang) or MESSAGES.get(code, {}).get("en", code)