import json
import urllib.error
import urllib.request
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from app.config import settings


class BaseModelAdapter(ABC):
    """Abstract interface for optional external LLM providers."""

    @abstractmethod
    def analyze_complaint(self, title: str, description: str) -> Optional[Dict[str, str]]:
        """Return structured language, category, priority, and summary, or None on failure."""


class OpenAICompatibleAdapter(BaseModelAdapter):
    """Zero-SDK HTTP adapter for OpenAI-compatible chat completion endpoints."""

    ALLOWED_CATEGORIES = {
        "Billing & Payments",
        "Technical & Outage",
        "Account & Security",
        "Delivery & Logistics",
        "Service Quality",
        "General Inquiry",
    }
    ALLOWED_PRIORITIES = {"High", "Medium", "Low"}

    def __init__(self) -> None:
        self.api_key = settings.LLM_API_KEY
        self.api_url = settings.LLM_API_URL
        self.model = settings.LLM_MODEL
        self.timeout = settings.LLM_TIMEOUT_SECONDS

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_url)

    def analyze_complaint(self, title: str, description: str) -> Optional[Dict[str, str]]:
        if not self.is_configured:
            return None

        system_prompt = (
            "You are a customer complaint triage assistant. Analyze the complaint and respond ONLY "
            "with valid JSON containing keys: 'language', 'category', 'priority', 'summary'. "
            f"'category' must be one of: {sorted(self.ALLOWED_CATEGORIES)}. "
            "'priority' must be one of: ['High', 'Medium', 'Low']. "
            "'summary' must be a concise 1-sentence English summary under 180 characters."
        )
        user_prompt = f"Title: {title}\nDescription: {description}"

        payload: Dict[str, Any] = {
            "model": self.model,
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        req = urllib.request.Request(
            self.api_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                raw_content = body["choices"][0]["message"]["content"]
                parsed = json.loads(raw_content)

                category = parsed.get("category")
                priority = parsed.get("priority")
                language = str(parsed.get("language", "")).strip()
                summary = str(parsed.get("summary", "")).strip()

                if (
                    category in self.ALLOWED_CATEGORIES
                    and priority in self.ALLOWED_PRIORITIES
                    and language
                    and summary
                ):
                    return {
                        "language": language,
                        "category": category,
                        "priority": priority,
                        "summary": summary[:200],
                    }
                return None
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError, json.JSONDecodeError):
            return None
