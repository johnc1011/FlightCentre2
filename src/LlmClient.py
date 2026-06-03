import logging
import os
import time
from typing import Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import LLM_MODEL as _DEFAULT_MODEL

logger = logging.getLogger(__name__)


class LlmClient:
    def __init__(self, api_key: Optional[str] = None):
        if api_key is None:
            load_dotenv()
            api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not set in .env")
        self._client = genai.Client(api_key=api_key)

    def complete(
        self,
        prompt: str,
        use_search: bool = False,
        model: Optional[str] = None,
        retries: int = 2,
        retry_delay: float = 3.0,
    ) -> str:
        """Return the response text from the LLM.

        Retries up to `retries` times on transient API failures.
        """
        resolved_model = model or _DEFAULT_MODEL
        logger.info("LLM call: model=%s use_search=%s", resolved_model, use_search)
        logger.debug("LLM prompt:\n%s", prompt)

        kwargs = {"model": resolved_model, "contents": prompt}
        if use_search:
            kwargs["config"] = types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
            )

        last_exc: Exception | None = None
        for attempt in range(1, retries + 2):
            try:
                response = self._client.models.generate_content(**kwargs)
                text = response.text or ""
                logger.debug(
                    "LLM response received, length=%d (attempt %d)", len(text), attempt
                )
                if not text:
                    raise ValueError("LLM returned empty response (possible content filter or model error)")
                return text
            except Exception as exc:
                last_exc = exc
                if attempt <= retries:
                    logger.warning(
                        "LLM call failed (attempt %d/%d): %s — retrying in %.0fs",
                        attempt, retries + 1, exc, retry_delay,
                    )
                    time.sleep(retry_delay)
                else:
                    logger.error(
                        "LLM call failed after %d attempts: %s", retries + 1, exc
                    )

        raise last_exc
