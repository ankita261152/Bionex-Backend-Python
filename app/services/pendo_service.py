from __future__ import annotations

import logging
import time
from typing import Any

import httpx

logger = logging.getLogger(__name__)

PENDO_TRACK_URL = "https://data.pendo.io/data/track"
PENDO_INTEGRATION_KEY = "95c7cbe8-7582-4069-a079-a34e5a09576e"


def track_event(
    event: str,
    visitor_id: str,
    account_id: str = "system",
    properties: dict[str, Any] | None = None,
    ip: str | None = None,
    user_agent: str | None = None,
    url: str | None = None,
) -> None:
    """Send a track event to the Pendo Track API.

    Never raises — errors are logged so tracking failures never break the
    main request flow.
    """
    body: dict[str, Any] = {
        "type": "track",
        "event": event,
        "visitorId": visitor_id,
        "accountId": account_id,
        "timestamp": int(time.time() * 1000),
    }
    if properties:
        body["properties"] = properties

    context: dict[str, str] = {}
    if ip:
        context["ip"] = ip
    if user_agent:
        context["userAgent"] = user_agent
    if url:
        context["url"] = url
    if context:
        body["context"] = context

    try:
        with httpx.Client(timeout=5.0) as client:
            client.post(
                PENDO_TRACK_URL,
                json=body,
                headers={
                    "Content-Type": "application/json",
                    "x-pendo-integration-key": PENDO_INTEGRATION_KEY,
                },
            )
    except Exception:
        logger.warning("Failed to send Pendo track event: %s", event, exc_info=True)
