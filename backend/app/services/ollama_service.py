
import json
import logging
import time

from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.core.config import settings


logger = logging.getLogger(__name__)


class OllamaError(Exception):
    pass


def chat_with_ollama(messages: list[dict], tools: list[dict]) -> dict:
    url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/chat"

    payload = {
        "model": settings.OLLAMA_MODEL,
        "messages": messages,
        "tools": tools,
        "stream": False,
        "keep_alive": "30m",
        "options": {
            "temperature": 0.1,
            "num_ctx": 4096,
            "num_predict": 512
        }
    }

    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    start_time = time.perf_counter()

    try:
        with urlopen(
            request,
            timeout=settings.OLLAMA_TIMEOUT_SECONDS
        ) as response:
            result = json.loads(response.read().decode("utf-8"))

    except HTTPError as exc:
        raise OllamaError(
            f"Ollama returned HTTP {exc.code}"
        ) from exc

    except (URLError, TimeoutError, OSError) as exc:
        raise OllamaError(
            "Could not connect to Ollama. Check that Ollama is running."
        ) from exc

    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise OllamaError(
            "Ollama returned an invalid response."
        ) from exc

    wall_time = time.perf_counter() - start_time

    if result.get("done_reason") == "length":
        logger.warning(
            "Ollama response reached the generation token limit."
        )

    def seconds(field):
        value = result.get(field)
        return round(value / 1_000_000_000, 3) if value else 0

    print(
        f"\nOLLAMA PERFORMANCE"
        f"\nWall time: {wall_time:.2f}s"
        f"\nTotal duration: {seconds('total_duration'):.2f}s"
        f"\nModel loading: {seconds('load_duration'):.2f}s"
        f"\nPrompt processing: {seconds('prompt_eval_duration'):.2f}s"
        f"\nText generation: {seconds('eval_duration'):.2f}s"
        f"\nInput tokens: {result.get('prompt_eval_count', 0)}"
        f"\nOutput tokens: {result.get('eval_count', 0)}\n",
        flush=True
    )

    message = result.get("message")

    if not isinstance(message, dict):
        raise OllamaError("Ollama response did not contain a message.")

    return message
