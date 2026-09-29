import os
import requests
import concurrent.futures
import time

API_KEY = os.environ.get(
    "NVIDIA_API_KEY",
    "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"
)
LLM_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

def fetch_field(field_name, species):
    prompt = f"Write one concise, scientific sentence describing the {field_name} of a {species}. Do not include any formatting or conversational text."
    try:
        resp = requests.post(LLM_URL, headers=HEADERS, json={
            "model": "meta/llama-3.2-11b-vision-instruct",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
            "max_tokens": 100
        }, timeout=10)
        if resp.status_code == 200:
            return field_name, resp.json()["choices"][0]["message"]["content"].strip()
        else:
            return field_name, f"Error {resp.status_code}"
    except Exception as e:
        return field_name, f"Error: {e}"

t0 = time.time()
fields = ["diet", "habitat", "behavior", "ecology", "scientific_information"]
results = {}
with concurrent.futures.ThreadPoolExecutor() as executor:
    futures = {executor.submit(fetch_field, f, "Husky"): f for f in fields}
    for future in concurrent.futures.as_completed(futures):
        f_name, res = future.result()
        results[f_name] = res

print(f"Time: {time.time() - t0}")
for k, v in results.items():
    print(f"{k}: {v}")
