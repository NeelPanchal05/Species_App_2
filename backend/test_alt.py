import os
import requests

API_KEY = os.environ.get(
    "NVIDIA_API_KEY",
    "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"
)
LLM_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

for model in ["nvidia/llama-3.1-nemotron-51b-instruct", "meta/llama3-chatqa-1.5-70b", "meta/codellama-70b"]:
    try:
        print(f"Testing {model}...")
        resp = requests.post(LLM_URL, headers=HEADERS, json={
            "model": model,
            "messages": [{"role": "user", "content": "Write a 2 sentence fact about a dog."}],
            "max_tokens": 50
        }, timeout=10)
        print("Status:", resp.status_code)
        if resp.status_code == 200:
            print("Response:", resp.json()["choices"][0]["message"]["content"])
        else:
            print("Error:", resp.text[:100])
    except Exception as e:
        print("Error:", e)
