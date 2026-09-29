import os
import requests
import time

API_KEY = os.environ.get(
    "NVIDIA_API_KEY",
    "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"
)
LLM_URL = "https://integrate.api.nvidia.com/v1/chat/completions"

HEADERS_LLM = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

prompt = """Generate a comprehensive biological profile for the exact species 'Poodle' in JSON format:
{
  "living_being_name": "Poodle",
  "description": "Long detailed paragraph here...",
  "habitat": "Long detailed paragraph here...",
  "diet": "Long detailed paragraph here...",
  "behavior": "Long detailed paragraph here...",
  "scientific_information": "Long detailed paragraph here..."
}
Output valid JSON only. Avoid markdown formatting like ```json."""

for model in ["meta/llama-3.2-90b-vision-instruct", "meta/llama2-70b"]:
    print(f"Testing {model}...")
    t0 = time.time()
    try:
        resp = requests.post(LLM_URL, headers=HEADERS_LLM, json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
            "max_tokens": 900
        }, timeout=15)
        print("Status:", resp.status_code)
        if resp.status_code == 200:
            print("Time:", time.time() - t0)
            print("Response length:", len(resp.text))
        else:
            print("Error:", resp.text[:100])
    except Exception as e:
        print("Error:", e)
