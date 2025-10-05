"""Application configuration helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict
import os
import json

DEFAULT_SCRAPER_HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Content-Type": "application/json",
}


@dataclass
class AppConfig:
    """Configuration container for the application."""

    scraper_api_url: str = "https://deep-scraper-96.created.app/api/deep-scrape"
    scraper_headers: Dict[str, str] = field(default_factory=lambda: DEFAULT_SCRAPER_HEADERS.copy())
    openai_base_url: str = "https://openrouter.ai/api/v1"
    openai_model: str = "openai/gpt-oss-20b:free"
    openai_api_key: str = ""
    prompt_template: str = (
        "You are AURA, an advanced hedge fund analysis engine.\n"
        "Analyze ALL the following data deeply and output clearly in text (no JSON).\n\n"
        "For each company, include:\n"
        "1. Company Name, Sector, Country\n"
        "2. Hedge Fund Investors (names + amounts if found)\n"
        "3. Insider Transactions (who bought/sold, when, how much)\n"
        "4. Reasons Hedge Funds Invest (3–6 tangible points)\n"
        "5. Risk Notes (1–3 key concerns)\n"
        "6. Boom Potential: High / Medium / Low\n"
        "7. Investment Strategy:\n"
        "   - Entry timing (now, on dip, post-earnings, etc.)\n"
        "   - Strategy type (growth, momentum, value, defensive, options)\n"
        "   - Holding period (short/medium/long)\n"
        "   - Exit signals (2–3 concrete ones)\n"
        "8. Correlations (hedge fund behavior vs fundamentals)\n"
        "9. Global Trend Conclusion (3–5 hedge fund behavior patterns)\n"
        "10. Add a 1–2 min video narration script summarizing everything engagingly and professionally.\n\n"
        "Be detailed, analytical, and use professional formatting."
    )

    @classmethod
    def from_env(cls) -> "AppConfig":
        """Load configuration values from environment variables."""

        headers = DEFAULT_SCRAPER_HEADERS.copy()
        if header_json := os.environ.get("SCRAPER_HEADERS_JSON"):
            try:
                headers = json.loads(header_json)
            except json.JSONDecodeError as exc:
                raise ValueError("SCRAPER_HEADERS_JSON is not valid JSON") from exc

        return cls(
            scraper_api_url=os.environ.get("SCRAPER_API_URL", cls.scraper_api_url),
            scraper_headers=headers,
            openai_base_url=os.environ.get("OPENAI_BASE_URL", cls.openai_base_url),
            openai_model=os.environ.get("OPENAI_MODEL", cls.openai_model),
            openai_api_key=os.environ.get("OPENAI_API_KEY", ""),
        )


__all__ = ["AppConfig", "DEFAULT_SCRAPER_HEADERS"]
