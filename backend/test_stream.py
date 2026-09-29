import os
import requests
import json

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
  "description": "A detailed paragraph..."
}
Output valid JSON only. Avoid markdown formatting."""

try:
    resp = requests.post(LLM_URL, headers=HEADERS_LLM, json={
        "model": "meta/llama-3.2-11b-vision-instruct",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": 900,
        "stream": True
    }, timeout=15)
    
    print("Status:", resp.status_code)
    
    output = ""
    for line in resp.iter_lines():
        if line:
            decoded = line.decode("utf-8")
            if decoded.startswith("data: "):
                data_str = decoded[6:]
                if data_str == "[DONE]":
                    break
                try:
                    data_json = json.loads(data_str)
                    content = data_json["choices"][0]["delta"].get("content", "")
                    output += content
                    print(content, end="", flush=True)
                except:
                    pass
    print("\n\nFinal Output length:", len(output))
except Exception as e:
    print("Error:", e)
