import os
import requests

API_KEY = os.environ.get(
    "NVIDIA_API_KEY",
    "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"
)
url = "https://integrate.api.nvidia.com/v1/models"
headers = {"Authorization": f"Bearer {API_KEY}"}

try:
    resp = requests.get(url, headers=headers)
    if resp.status_code == 200:
        models = resp.json()["data"]
        print("Available models:")
        for m in models:
            print("-", m["id"])
    else:
        print("Error:", resp.status_code, resp.text)
except Exception as e:
    print("Error:", e)
