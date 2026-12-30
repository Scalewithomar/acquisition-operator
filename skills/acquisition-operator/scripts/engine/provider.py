"""Text generation only. No tool execution from provider responses."""

import os, json
from urllib.request import Request, build_opener, HTTPRedirectHandler, ProxyHandler
from urllib.parse import urlsplit
from .core import require, text


class RejectRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def endpoint(provider):
    base = (
        os.getenv("AO_BASE_URL")
        or {
            "ollama": "http://127.0.0.1:11434",
            "compatible": "http://127.0.0.1:1234/v1",
        }[provider]
    )
    u = urlsplit(base)
    local = u.hostname in ("localhost", "127.0.0.1", "::1")
    require(
        u.hostname
        and not u.username
        and not u.password
        and not u.query
        and not u.fragment
        and (u.scheme == "https" or (local and u.scheme == "http")),
        "Use HTTPS or loopback and no URL credentials",
    )
    return base.rstrip("/") + (
        "/api/chat" if provider == "ollama" else "/chat/completions"
    ), local


def generate(provider, model, system, data, max_tokens, timeout):
    url, local = endpoint(provider)
    payload = dict(
        model=model,
        stream=False,
        messages=[dict(role="system", content=system), dict(role="user", content=data)],
    )
    headers = {"Content-Type": "application/json"}
    if provider == "ollama":
        payload.update(
            format="json", options={"temperature": 0.15, "num_predict": max_tokens}
        )
    else:
        payload.update(max_tokens=max_tokens)
        if os.getenv("AO_API_KEY") and not local:
            headers["Authorization"] = "Bearer " + os.environ["AO_API_KEY"]
    req = Request(url, json.dumps(payload).encode(), headers)
    try:
        with build_opener(ProxyHandler({}), RejectRedirect()).open(
            req, timeout=timeout
        ) as r:
            raw = r.read(1_000_001)
        require(len(raw) <= 1_000_000, "Model response too large")
        body = json.loads(raw)
        result = (body if provider == "ollama" else body["choices"][0])["message"][
            "content"
        ]
        require(text(result, 60000), "No model content")
        return json.loads(result)
    except Exception:
        raise ValueError(
            "Model request failed or was not a single JSON object. Check URL, model, credentials and limits."
        ) from None
