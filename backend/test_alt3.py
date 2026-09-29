import os
import requests

API_KEY = os.environ.get(
    "NVIDIA_API_KEY",
    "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"
)
LLM_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

prompt = """Generate a comprehensive biological profile for the exact species 'Poodle' in JSON format:
{
  "living_being_name": "Poodle",
  "scientific_name": "Canis lupus familiaris",
  "common_names": ["Poodle"],
  "taxonomy": {
    "kingdom": "Animalia",
    "phylum": "Chordata",
    "class": "Mammalia",
    "order": "Carnivora",
    "family": "Canidae",
    "genus": "Canis",
    "species": "lupus familiaris"
  },
  "description": "Short description...",
  "scientific_information": "Short info...",
  "ecology": "Short ecology...",
  "habitat": "Short habitat...",
  "survival_environment": "Short environment...",
  "conservation_status": "Not Evaluated",
  "diet": "Short diet...",
  "behavior": "Short behavior...",
  "fun_facts": ["Fact 1", "Fact 2"]
}
Output valid JSON only. Avoid markdown formatting."""

for model in ["nvidia/nemotron-4-340b-instruct", "mistralai/mistral-large-2-instruct", "google/gemma-3-12b-it"]:
    try:
        print(f"Testing {model}...")
        resp = requests.post(LLM_URL, headers=HEADERS, json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 500,
            "temperature": 0.2
        }, timeout=15)
        print("Status:", resp.status_code)
        if resp.status_code == 200:
            print("Response:", resp.json()["choices"][0]["message"]["content"][:100], "...")
        else:
            print("Error:", resp.text[:100])
    except Exception as e:
        print("Error:", e)
