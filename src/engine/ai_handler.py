import logging

import pygame

from config import AI_MODEL, AI_TIMEOUT_SECONDS, API_BASE_URL, API_KEY

from .taunts import fallback_taunt

try:
    from openai import OpenAI
except ImportError:  # the game still runs without the optional AI package
    OpenAI = None

OPENAI_REPLY_EVENT = pygame.USEREVENT + 1
logger = logging.getLogger(__name__)


def _request_taunt(api_key, prompt):
    """Ask the chat API for a taunt. Raises on any failure."""
    client = OpenAI(
        api_key=api_key,
        base_url=API_BASE_URL,
        timeout=AI_TIMEOUT_SECONDS,
        max_retries=0,
    )
    response = client.chat.completions.create(
        model=AI_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    reply = response.choices[0].message.content
    if not isinstance(reply, str) or not reply.strip():
        raise ValueError("empty reply")
    return reply.strip()


def fetch_completion(prompt, phase=1):
    """Send an AI prompt and post its response back to the Pygame loop.

    Falls back to a built-in taunt when there is no API key, the `openai`
    package is missing, or the request fails or times out.
    """
    api_key = (API_KEY or "").strip()
    reply = None
    if not api_key:
        logger.warning("METIS_API_KEY is not set; using a fallback boss taunt.")
    elif OpenAI is None:
        logger.warning("The openai package is not installed; using a fallback taunt.")
    else:
        try:
            reply = _request_taunt(api_key, prompt)
        except Exception as error:
            error_message = str(error).replace(api_key, "<redacted>")
            logger.warning(
                "AI taunt request failed (%s): %s",
                type(error).__name__,
                error_message,
            )

    if reply is None:
        reply = fallback_taunt(phase)
    pygame.event.post(pygame.event.Event(OPENAI_REPLY_EVENT, {"reply": reply}))
