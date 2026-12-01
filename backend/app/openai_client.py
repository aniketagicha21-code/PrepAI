import httpx
from openai import OpenAI

from app.config import settings

# Keep well under the function's maxDuration so a stalled call fails with a clear error.
_TIMEOUT = httpx.Timeout(60.0, connect=10.0)

openai_client = OpenAI(
    api_key=settings.openai_api_key,
    timeout=_TIMEOUT,
    max_retries=1,
)
