from app.ai.baseline import run_baseline_pipeline
from app.ai.duplicate import find_similar_complaints
from app.ai.hybrid_engine import HybridComplaintAI
from app.ai.llm_adapter import BaseModelAdapter


class FailingAdapter(BaseModelAdapter):
    def analyze_complaint(self, title: str, description: str):
        return None


def test_baseline_hindi_billing():
    res = run_baseline_pipeline(
        "दो बार भुगतान कट गया है",
        "मेरा मासिक बिल दो बार कट गया है और मुझे अभी तक रिफंड नहीं मिला है।",
    )
    assert res["language"] == "Hindi / Devanagari"
    assert res["category"] == "Billing & Payments"
    assert res["department"] == "Finance & Billing Ops"
    assert res["ai_mode"] == "baseline-rules"


def test_hybrid_fallback_when_llm_unavailable():
    engine = HybridComplaintAI(adapter=FailingAdapter())
    res = engine.process(
        "502 Bad Gateway error",
        "Production server is down with a 502 error and blocking users.",
    )
    assert res["category"] == "Technical & Outage"
    assert res["priority"] == "High"
    assert res["ai_mode"] == "baseline-rules"


def test_tfidf_duplicate_detection():
    existing = [
        {
            "id": 1,
            "title": "Dashboard login loop and 502 server error",
            "description": "Operations team gets a 502 Bad Gateway error opening the analytics portal.",
            "status": "In Progress",
            "department": "Tier-2 Engineering Support",
        }
    ]
    matches = find_similar_complaints(
        "502 Bad Gateway error on analytics portal",
        "Getting a 502 server error when opening the analytics portal.",
        existing,
        threshold=0.25,
    )
    assert len(matches) == 1
    assert matches[0]["id"] == 1
    assert matches[0]["similarity_score"] >= 0.25
