#!/usr/bin/env python3

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


DEFAULT_MODEL = "gemini-3.1-pro-preview"
DEFAULT_QUESTION = "基于缓存内容，只回答 OK"


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Create a Gemini explicit cache through a Gemini-compatible router, "
            "then call generateContent with cachedContent and report cache usage."
        )
    )
    parser.add_argument(
        "--base-url",
        required=True,
        help=(
            "Router or Gemini-compatible base URL, for example https://router.example.com, "
            "https://router.example.com/gemini, or https://router.example.com/v1beta."
        ),
    )
    parser.add_argument(
        "--api-prefix",
        default="v1beta",
        help=(
            "Path prefix appended to --base-url when it is not already present. "
            "Default: v1beta. Use '' when --base-url already points at the exact Gemini API root."
        ),
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("GEMINI_API_KEY", ""),
        help="API key. Defaults to GEMINI_API_KEY.",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Model name. Default: {DEFAULT_MODEL}.",
    )
    parser.add_argument(
        "--auth-mode",
        choices=("bearer", "query"),
        default="bearer",
        help="Use Authorization: Bearer <key> or ?key=<key>. Default: bearer.",
    )
    parser.add_argument(
        "--ttl",
        default="600s",
        help="Cache TTL duration. Default: 600s.",
    )
    parser.add_argument(
        "--cache-name",
        default="",
        help=(
            "Use an existing cachedContent resource name and skip cache creation, "
            "for example cachedContents/abc123."
        ),
    )
    parser.add_argument(
        "--cache-create-path",
        default="cachedContents",
        help=(
            "Relative path used to create cache. Default: cachedContents. "
            "Change this only if your router exposes a non-standard cache creation path."
        ),
    )
    parser.add_argument(
        "--context-file",
        default="",
        help="Optional file containing the long context to cache.",
    )
    parser.add_argument(
        "--question",
        default=DEFAULT_QUESTION,
        help=f"Question used in the generateContent request. Default: {DEFAULT_QUESTION}.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=120,
        help="HTTP request timeout in seconds. Default: 120.",
    )
    return parser.parse_args()


def normalize_base_url(base_url, api_prefix):
    normalized = base_url.strip().rstrip("/")
    if not normalized:
        raise ValueError("--base-url cannot be empty.")

    prefix = api_prefix.strip().strip("/")
    if not prefix:
        return normalized

    if normalized.endswith(f"/{prefix}") or normalized.endswith("/v1beta") or normalized.endswith("/v1"):
        return normalized

    return f"{normalized}/{prefix}"


def build_url(base_url, path, api_key, auth_mode):
    url = f"{base_url}/{path.lstrip('/')}"
    if auth_mode != "query":
        return url

    separator = "&" if "?" in url else "?"
    return f"{url}{separator}{urllib.parse.urlencode({'key': api_key})}"


def build_default_context():
    paragraph = (
        "This is a deterministic long context block for testing Gemini explicit prompt caching. "
        "It contains routing notes, billing expectations, operational constraints, retry behavior, "
        "observability requirements, cache validation instructions, and repeated neutral details. "
        "Treat every sentence as part of the cached source material. "
    )
    return "\n".join(f"Block {index}: {paragraph}" for index in range(1, 950))


def load_context(context_file):
    if not context_file:
        return build_default_context()

    with open(context_file, "r", encoding="utf-8") as file:
        content = file.read()
    if not content.strip():
        raise ValueError(f"Context file is empty: {context_file}")
    return content


def make_headers(api_key, auth_mode):
    headers = {"Content-Type": "application/json"}
    if auth_mode == "bearer":
        headers["Authorization"] = f"Bearer {api_key}"
    return headers


def post_json(url, headers, payload, timeout):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    started_at = time.monotonic()

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8", errors="replace")
            elapsed_ms = round((time.monotonic() - started_at) * 1000)
            return response.status, raw, parse_json(raw), elapsed_ms
    except urllib.error.HTTPError as error:
        raw = error.read().decode("utf-8", errors="replace")
        elapsed_ms = round((time.monotonic() - started_at) * 1000)
        return error.code, raw, parse_json(raw), elapsed_ms
    except urllib.error.URLError as error:
        raise RuntimeError(f"Request failed: {error}") from error


def parse_json(raw):
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


def extract_text(response_json):
    parts = response_json.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    texts = []
    for part in parts:
        text = part.get("text")
        if text:
            texts.append(text)
    return "".join(texts)


def print_json(label, value):
    print(label)
    print(json.dumps(value, ensure_ascii=False, indent=2))


def print_error_and_exit(step, status, raw, parsed):
    print(f"{step} failed. status={status}", file=sys.stderr)
    if parsed is not None:
        print(json.dumps(parsed, ensure_ascii=False, indent=2), file=sys.stderr)
    elif raw:
        print(raw[:2000], file=sys.stderr)
    if step == "create_cache" and status == 404:
        print(
            "\nThe cache creation endpoint returned 404. This usually means the router base URL "
            "does not expose Gemini native cachedContents API at the printed URL.",
            file=sys.stderr,
        )
        print(
            "Check the router's Gemini passthrough prefix. Examples to try:",
            file=sys.stderr,
        )
        print(
            "  --base-url https://api.clawdrouter.com/gemini",
            file=sys.stderr,
        )
        print(
            "  --base-url https://api.clawdrouter.com/google",
            file=sys.stderr,
        )
        print(
            "  --base-url https://api.clawdrouter.com/v1beta",
            file=sys.stderr,
        )
        print(
            "If the router only supports /v1/chat/completions, Gemini explicit caching cannot be "
            "tested through this script because cachedContents is not part of the OpenAI-compatible API.",
            file=sys.stderr,
        )
        print(
            "If generateContent is supported but cache creation uses another path, rerun with "
            "--cache-create-path <path>. If you already have a cache name, rerun with "
            "--cache-name cachedContents/...",
            file=sys.stderr,
        )
    sys.exit(1)


def create_cache(config, base_url, headers, context):
    url = build_url(base_url, config.cache_create_path, config.api_key, config.auth_mode)
    payload = {
        "model": f"models/{config.model}",
        "contents": [
            {
                "role": "user",
                "parts": [{"text": context}],
            }
        ],
        "ttl": config.ttl,
    }

    print(f"[1/2] Creating explicit cache: {url}")
    status, raw, parsed, elapsed_ms = post_json(url, headers, payload, config.timeout)
    print(f"create_cache_status={status} elapsed_ms={elapsed_ms}")

    if status < 200 or status >= 300 or not isinstance(parsed, dict):
        print_error_and_exit("create_cache", status, raw, parsed)

    cache_name = parsed.get("name")
    if not cache_name:
        print_error_and_exit("create_cache", status, raw, parsed)

    print(f"cache_name={cache_name}")
    return cache_name, parsed


def generate_with_cache(config, base_url, headers, cache_name):
    path = f"models/{urllib.parse.quote(config.model, safe='')}:generateContent"
    url = build_url(base_url, path, config.api_key, config.auth_mode)
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": config.question}],
            }
        ],
        "generationConfig": {
            "temperature": 0,
            "maxOutputTokens": 16,
        },
        "cachedContent": cache_name,
    }

    print(f"\n[2/2] Calling generateContent with cachedContent: {url}")
    status, raw, parsed, elapsed_ms = post_json(url, headers, payload, config.timeout)
    print(f"generate_status={status} elapsed_ms={elapsed_ms}")

    if status < 200 or status >= 300 or not isinstance(parsed, dict):
        print_error_and_exit("generateContent", status, raw, parsed)

    return parsed


def report_result(response_json):
    output_text = extract_text(response_json)
    usage = response_json.get("usageMetadata") or {}
    cached_tokens = usage.get("cachedContentTokenCount")

    print("\noutput_preview:")
    print((output_text or "").strip()[:500] or "(empty)")

    print_json("\nusageMetadata:", usage)

    if isinstance(cached_tokens, (int, float)) and cached_tokens > 0:
        print(f"\ncache_result=CACHE_HIT cachedContentTokenCount={cached_tokens}")
    elif "cachedContentTokenCount" in usage:
        print(f"\ncache_result=CACHE_MISS_OR_NOT_REPORTED cachedContentTokenCount={cached_tokens}")
    else:
        print(
            "\ncache_result=CACHE_MISS_OR_NOT_REPORTED "
            "cachedContentTokenCount is missing; the router may have hit cache but not exposed usageMetadata."
        )


def main():
    config = parse_args()
    if not config.api_key:
        print("Missing API key. Use --api-key or set GEMINI_API_KEY.", file=sys.stderr)
        sys.exit(2)

    try:
        base_url = normalize_base_url(config.base_url, config.api_prefix)
        context = "" if config.cache_name else load_context(config.context_file)
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)

    headers = make_headers(config.api_key, config.auth_mode)

    print(f"base_url={base_url}")
    print(f"model={config.model}")
    print(f"auth_mode={config.auth_mode}")
    if config.cache_name:
        print(f"cache_name={config.cache_name}")
        print("context_chars=0 (skipped cache creation)")
    else:
        print(f"context_chars={len(context)}")

    if config.cache_name:
        cache_name = config.cache_name
    else:
        cache_name, cache_response = create_cache(config, base_url, headers, context)
        print_json("\ncreate_cache_response:", cache_response)

    generate_response = generate_with_cache(config, base_url, headers, cache_name)
    report_result(generate_response)


if __name__ == "__main__":
    main()
