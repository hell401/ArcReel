"""Serialize RainNexus H3 frames at dispatch, keeping the job engine's recovery contract."""

import base64
import json

import httpx2

from arcreel_market_core.endpoint_definition import RenderedRequest
from lib.backends.backend_runtime import request_with_scoped_credentials


async def submit_h3(client: httpx2.AsyncClient, request: RenderedRequest, key: str, ratio: object) -> httpx2.Response:
    if not isinstance(request.body, dict) or ratio not in (None, "", "16:9", "adaptive", "auto"):
        raise ValueError("RainNexus H3 only produces landscape video (16:9)")
    params = dict(request.body)
    duration = params.get("duration")
    if type(duration) is not int or not 1 <= duration <= (8 if params.get("resolution") == "1080p" else 15):
        raise ValueError("Invalid duration for RainNexus H3 resolution")
    files = {}
    for field in ("first_frame", "last_frame"):
        source = params.pop(field, None)
        if not source:
            continue
        if not isinstance(source, str):
            raise ValueError("Expected a frame image")
        prefix, _, encoded = source.partition(",")
        mime = prefix.removeprefix("data:").removesuffix(";base64")
        if mime not in {"image/jpeg", "image/png", "image/webp"}:
            raise ValueError("RainNexus H3 requires inline PNG/JPEG/WebP frames")
        content = base64.b64decode(encoded, validate=True)
        if not 0 < len(content) <= 32 * 1024**2:
            raise ValueError("Invalid frame size")
        files[field] = (field + "." + mime.split("/")[1], content, mime)
    if "last_frame" in files and "first_frame" not in files:
        raise ValueError("Last frame requires a first frame")
    return await request_with_scoped_credentials(
        client,
        "POST",
        request.url,
        headers={**request.headers, "Idempotency-Key": key},
        auth_query=request.auth_query,
        files=files or None,
        json=None if files else params,
        data={"parameters": json.dumps(params, ensure_ascii=False)} if files else None,
    )
