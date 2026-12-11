from typing import Dict

from app.ai.baseline import route_department, run_baseline_pipeline
from app.ai.llm_adapter import BaseModelAdapter, OpenAICompatibleAdapter


class HybridComplaintAI:
    """
    Hybrid AI Orchestrator:
    1. Always computes deterministic rule-based baseline first.
    2. Enhances language detection, classification, and summary via optional LLM adapter if available.
    3. Enforces deterministic department routing so downstream workflows stay predictable.
    """

    def __init__(self, adapter: BaseModelAdapter | None = None) -> None:
        self.adapter = adapter or OpenAICompatibleAdapter()

    def process(self, title: str, description: str) -> Dict[str, str]:
        baseline_result = run_baseline_pipeline(title, description)

        llm_result = self.adapter.analyze_complaint(title, description)
        if llm_result is None:
            return baseline_result

        category = llm_result["category"]
        priority = llm_result["priority"]
        department = route_department(category, priority)

        return {
            "language": llm_result["language"],
            "category": category,
            "priority": priority,
            "department": department,
            "summary": llm_result["summary"],
            "ai_mode": "hybrid-llm",
        }


hybrid_ai = HybridComplaintAI()
