"""LLM-based hedge fund analysis routines."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, TYPE_CHECKING

from .config import AppConfig


if TYPE_CHECKING:  # pragma: no cover - used only for type checkers
    from openai import OpenAI


@dataclass
class HedgeFundAnalyzer:
    """Wrapper around the OpenAI client to analyze scraped datasets."""

    config: AppConfig

    def _client(self) -> "OpenAI":
        from openai import OpenAI  # Imported lazily to allow --help without dependency

        if not self.config.openai_api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Provide a valid key via the environment before running the analysis."
            )

        return OpenAI(
            base_url=self.config.openai_base_url,
            api_key=self.config.openai_api_key,
        )

    def analyze(self, raw_text: str, site_url: str = "https://mysite.com", site_name: str = "MyQuantApp") -> str:
        """Send the aggregated dataset to the LLM for in-depth analysis."""

        client = self._client()
        completion = client.chat.completions.create(
            extra_headers={"HTTP-Referer": site_url, "X-Title": site_name},
            model=self.config.openai_model,
            messages=[
                {"role": "system", "content": self.config.prompt_template},
                {"role": "user", "content": raw_text},
            ],
            max_tokens=40000,
        )
        choice = completion.choices[0]
        content: Optional[str] = getattr(choice.message, "content", None)
        if not content:
            raise RuntimeError("The language model returned an empty response")
        return content


__all__ = ["HedgeFundAnalyzer"]
