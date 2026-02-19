#!/usr/bin/env python3
"""
Multi-model API caller for Team of Rivals agent architecture.
Zero external dependencies — uses only Python stdlib.

Usage:
    python3 scripts/ask-model.py --model openai --prompt "Your prompt here"
    python3 scripts/ask-model.py --model gemini --prompt-file /path/to/prompt.txt
    python3 scripts/ask-model.py --model xai --prompt "Your prompt here"
    python3 scripts/ask-model.py --model openai --model-name gpt-4.1 --prompt "..."

Supported providers:
    openai     - OpenAI API (default: gpt-4.1)
    gemini     - Google Gemini API (default: gemini-2.5-pro)
    xai        - xAI Grok API (default: grok-4-1-fast-reasoning)
    anthropic  - Anthropic API (default: claude-opus-4-5-20250514)

API keys are read from .env in the project root (or ~/Claude/.env as fallback):
    OPENAI_API_KEY=sk-...
    GEMINI_API_KEY=AI...
    XAI_API_KEY=xai-...
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error

# Look for .env in current directory first, then ~/Claude/.env as fallback
ENV_PATHS = [
    os.path.join(os.getcwd(), ".env"),
    os.path.expanduser("~/Claude/.env"),
]

PROVIDERS = {
    "openai": {
        "url": "https://api.openai.com/v1/chat/completions",
        "env_key": "OPENAI_API_KEY",
        "default_model": "gpt-4.1",
    },
    "gemini": {
        "url_template": "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        "env_key": "GEMINI_API_KEY",
        "default_model": "gemini-2.5-pro",
    },
    "xai": {
        "url": "https://api.x.ai/v1/chat/completions",
        "env_key": "XAI_API_KEY",
        "default_model": "grok-4-1-fast-reasoning",
    },
    "anthropic": {
        "url": "https://api.anthropic.com/v1/messages",
        "env_key": "ANTHROPIC_API_KEY",
        "default_model": "claude-opus-4-5-20250514",
    },
}


def load_env():
    """Load API keys from .env file. Checks project root first, then ~/Claude/.env."""
    env = {}
    for env_path in ENV_PATHS:
        if os.path.exists(env_path):
            with open(env_path, "r") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, _, value = line.partition("=")
                    env[key.strip()] = value.strip().strip("\"'")
            break  # Use the first .env found
    return env


def call_openai(api_key, model, prompt, system_prompt=None):
    """Call OpenAI chat completions API."""
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    body = json.dumps({
        "model": model,
        "messages": messages,
        "temperature": 0.3,
    }).encode("utf-8")

    req = urllib.request.Request(
        PROVIDERS["openai"]["url"],
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"ERROR: OpenAI API returned {e.code}: {error_body}", file=sys.stderr)
        sys.exit(1)


def call_xai(api_key, model, prompt, system_prompt=None):
    """Call xAI Grok API (OpenAI-compatible chat completions)."""
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    body = json.dumps({
        "model": model,
        "messages": messages,
        "temperature": 0.3,
    }).encode("utf-8")

    req = urllib.request.Request(
        PROVIDERS["xai"]["url"],
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "xai-client/1.0",
            "Accept": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"ERROR: xAI API returned {e.code}: {error_body}", file=sys.stderr)
        sys.exit(1)


def call_anthropic(api_key, model, prompt, system_prompt=None):
    """Call Anthropic Messages API."""
    body_dict = {
        "model": model,
        "max_tokens": 16384,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system_prompt:
        body_dict["system"] = system_prompt

    body = json.dumps(body_dict).encode("utf-8")

    req = urllib.request.Request(
        PROVIDERS["anthropic"]["url"],
        data=body,
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["content"][0]["text"]
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"ERROR: Anthropic API returned {e.code}: {error_body}", file=sys.stderr)
        sys.exit(1)


def call_gemini(api_key, model, prompt, system_prompt=None):
    """Call Google Gemini API."""
    url = PROVIDERS["gemini"]["url_template"].format(model=model) + f"?key={api_key}"

    body_dict = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.3},
    }
    if system_prompt:
        body_dict["systemInstruction"] = {"parts": [{"text": system_prompt}]}

    body = json.dumps(body_dict).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["candidates"][0]["content"]["parts"][0]["text"]
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"ERROR: Gemini API returned {e.code}: {error_body}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Call external AI models via API")
    parser.add_argument("--model", required=True, choices=PROVIDERS.keys(),
                        help="Provider to use (openai, gemini, xai, anthropic)")
    parser.add_argument("--model-name", default=None,
                        help="Specific model name (e.g., gpt-4.1, gemini-2.5-pro)")
    parser.add_argument("--prompt", default=None,
                        help="The prompt text")
    parser.add_argument("--prompt-file", default=None,
                        help="Path to a file containing the prompt")
    parser.add_argument("--system-prompt", default=None,
                        help="System prompt text")
    parser.add_argument("--system-prompt-file", default=None,
                        help="Path to a file containing the system prompt")

    args = parser.parse_args()

    # Load prompt
    if args.prompt_file:
        with open(args.prompt_file, "r") as f:
            prompt = f.read()
    elif args.prompt:
        prompt = args.prompt
    else:
        print("ERROR: Must provide --prompt or --prompt-file", file=sys.stderr)
        sys.exit(1)

    # Load system prompt
    system_prompt = None
    if args.system_prompt_file:
        with open(args.system_prompt_file, "r") as f:
            system_prompt = f.read()
    elif args.system_prompt:
        system_prompt = args.system_prompt

    # Load API key
    env = load_env()
    provider = PROVIDERS[args.model]
    api_key = env.get(provider["env_key"]) or os.environ.get(provider["env_key"])

    if not api_key:
        print(f"ERROR: {provider['env_key']} not found in .env or environment",
              file=sys.stderr)
        sys.exit(1)

    model_name = args.model_name or provider["default_model"]

    # Call the appropriate API
    if args.model == "openai":
        result = call_openai(api_key, model_name, prompt, system_prompt)
    elif args.model == "xai":
        result = call_xai(api_key, model_name, prompt, system_prompt)
    elif args.model == "gemini":
        result = call_gemini(api_key, model_name, prompt, system_prompt)
    elif args.model == "anthropic":
        result = call_anthropic(api_key, model_name, prompt, system_prompt)

    print(result)


if __name__ == "__main__":
    main()
