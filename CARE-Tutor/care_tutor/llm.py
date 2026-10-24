"""Small OpenAI-compatible chat client with bounded transport retries."""

import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class LLMClient:
    def __init__(self, model=None, api_key=None, base_url=None, timeout=120, retries=3):
        self.model = model or os.getenv("CARE_TUTOR_MODEL", "gpt-3.5-turbo")
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        base = (base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        parsed = urlparse(base)
        if parsed.scheme not in ("https", "http") or not parsed.netloc or parsed.username or parsed.password:
            raise ValueError("Provide a valid API base URL without embedded credentials.")
        if parsed.scheme == "http" and parsed.hostname not in ("localhost", "127.0.0.1", "::1"):
            raise ValueError("Remote API endpoints must use HTTPS.")
        self.endpoint = base if base.endswith("/chat/completions") else base + "/chat/completions"
        if retries < 1 or timeout <= 0:
            raise ValueError("Retries and timeout must be positive.")
        self.timeout, self.retries = timeout, retries

    def complete(self, system, payload, temperature=0.3, max_tokens=1600):
        if not self.api_key:
            raise ValueError("Set OPENAI_API_KEY before making model calls.")
        body = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=True)},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }).encode("utf-8")
        request = Request(self.endpoint, data=body, headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + self.api_key,
        })
        for attempt in range(self.retries):
            try:
                with urlopen(request, timeout=self.timeout) as response:
                    result = json.load(response)
                content = result["choices"][0]["message"]["content"]
                if not isinstance(content, str) or not content.strip():
                    raise ValueError("The model returned no text content.")
                return content.strip()
            except HTTPError as exc:
                code = exc.code
                exc.close()
                if code not in (408, 429, 500, 502, 503, 504) or attempt == self.retries - 1:
                    raise RuntimeError(f"Model request failed with HTTP {code}.") from None
            except (URLError, TimeoutError, ConnectionError):
                if attempt == self.retries - 1:
                    raise RuntimeError("Model request failed after transport retries.") from None
            time.sleep(2 ** attempt)
        raise RuntimeError("Model request failed.")

    def json(self, system, payload, **kwargs):
        content = self.complete(system + "\nReturn a JSON object only, with no Markdown.", payload, **kwargs)
        if content.startswith("```") and content.endswith("```"):
            content = "\n".join(content.splitlines()[1:-1])
        try:
            result = json.loads(content, parse_constant=lambda _: (_ for _ in ()).throw(ValueError("Non-finite JSON number.")))
        except (json.JSONDecodeError, ValueError):
            raise ValueError("The model returned invalid JSON; no default scores were substituted.") from None
        if not isinstance(result, dict):
            raise ValueError("The model must return a JSON object.")
        return result
