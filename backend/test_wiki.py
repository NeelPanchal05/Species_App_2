import requests

def get_wiki(name):
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{name}"
    headers = {"User-Agent": "BiologyApp/1.0 (test@example.com)"}
    resp = requests.get(url, headers=headers)
    if resp.status_code == 200:
        data = resp.json()
        print(f"Name: {name}")
        print(f"Extract: {data.get('extract')}")
    else:
        print(f"Error {resp.status_code} for {name}")

get_wiki("Poodle")
get_wiki("Husky")
get_wiki("Squirrel")
