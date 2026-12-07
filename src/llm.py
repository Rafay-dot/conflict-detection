import json
import time
import os
import requests

_env = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
if os.path.exists(_env):
    for _line in open(_env):
        if "=" in _line and not _line.strip().startswith("#"):
            _k, _v = _line.strip().split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip().strip('"'))


def call_llm(provider, model, system, user, temperature=0.0, max_tokens=1500, json_mode=True):
    """Send one prompt and return the raw text of the model's answer."""
    if provider == "mock":
        return json.dumps({
            "conflicting_claim": "MOCK: placeholder claim",
            "conflict_type": "contradictory_results",
            "explanation": "MOCK output used to test the pipeline without an API key.",
        })

    if provider == "openai":
        base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        key = os.environ.get("OPENAI_API_KEY", "ollama")  # Ollama ignores the key
        messages = ([{"role": "system", "content": system}] if system else []) + [
            {"role": "user", "content": user}]
        body = {"model": model, "messages": messages,
                "temperature": temperature, "max_tokens": max_tokens}
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        r = requests.post(f"{base}/chat/completions", json=body,
                          headers={"Authorization": f"Bearer {key}"}, timeout=180)
        if r.status_code == 400 and json_mode:  # some servers do not support JSON mode
            return call_llm(provider, model, system, user, temperature, max_tokens, json_mode=False)

        if r.status_code == 429:
            time.sleep(30)
            return call_llm(provider, model, system, user, temperature, max_tokens, json_mode)
        
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]

    if provider == "anthropic":
        body = {"model": model, "max_tokens": max_tokens, "temperature": temperature,
                "messages": [{"role": "user", "content": user},
                             # pre-filling the answer forces JSON output (L04: "Pre-fill responses")
                             {"role": "assistant", "content": "{"}]}
        if system:
            body["system"] = system
        r = requests.post("https://api.anthropic.com/v1/messages", json=body,
                          headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"],
                                   "anthropic-version": "2023-06-01"}, timeout=180)
        r.raise_for_status()
        return "{" + "".join(b.get("text", "") for b in r.json()["content"])

    raise ValueError(f"Unknown provider: {provider}")
