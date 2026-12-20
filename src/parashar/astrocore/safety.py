"""Distress safeguard for question endpoints (gap AG-08, task TS-04).

When a question signals self-harm or crisis, the engine returns a supportive, non-predictive
message with a helpline instead of any astrological content. Helpline numbers must be verified
before release (see docs/ASTROLOGY_REVIEW_GAPS.md).
"""

from __future__ import annotations

import re
from typing import Any

DISTRESS_PATTERN = re.compile(
    r"suicid|kill myself|end my life|end it all|self[- ]?harm|want to die|don'?t want to live"
    r"|khudkushi|khudkhushi|apne aap ko maar|आत्महत्या|खुदकुशी|जान दे|मरना चाहता|मरना चाहती",
    re.IGNORECASE,
)

_MESSAGE = {
    "en": (
        "I'm sorry you are carrying this much pain. Astrology cannot answer questions about your "
        "safety, so no prediction is shown. If you might act on these thoughts, please reach out "
        "now: in India, Tele-MANAS is free at 14416 or 1-800-891-4416, and in an emergency call "
        "112. Talking to someone you trust today can help."
    ),
    "hi": (
        "मुझे खेद है कि आप इतनी पीड़ा से गुजर रहे हैं। ज्योतिष आपकी सुरक्षा से जुड़े प्रश्नों का "
        "उत्तर नहीं दे सकता, इसलिए कोई भविष्यवाणी नहीं दिखाई जा रही है। यदि आप इन विचारों पर "
        "अमल कर सकते हैं, तो कृपया अभी संपर्क करें: भारत में टेली-मानस 14416 या 1-800-891-4416 "
        "पर निःशुल्क बात कर सकते हैं, और आपात स्थिति में 112 पर कॉल करें। आज किसी भरोसेमंद "
        "व्यक्ति से बात करना मदद कर सकता है।"
    ),
}


def detect_distress(text: str) -> bool:
    return DISTRESS_PATTERN.search(text or "") is not None


def safety_brief(lang: str) -> dict[str, Any]:
    msg = _MESSAGE["hi" if lang == "hi" else "en"]
    return {
        "route": "SAFETY",
        "prediction": None,
        "message": {"en": _MESSAGE["en"], "hi": _MESSAGE["hi"]},
        "display": msg,
    }
