import os
import requests

API_KEY = os.environ.get(
    "NVIDIA_API_KEY",
    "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"
)
LLM_URL = "https://integrate.api.nvidia.com/v1/chat/completions"

HEADERS_LLM = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

resp = requests.post(LLM_URL, headers=HEADERS_LLM, json={
    "model": "meta/llama-3.2-11b-vision-instruct",
    "messages": [{"role": "user", "content": "Write a 1 sentence biological fact about a Poodle."}],
    "temperature": 0.2,
    "max_tokens": 100
}, timeout=10)
print("Status:", resp.status_code)
print("Result:", resp.json())
