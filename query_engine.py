import json
import requests
from time import perf_counter, sleep
from sys import argv
from os import getenv, environ
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

XYZ_URL = environ['API_XYZ_URL'].rstrip("/")
HEADERS = {"Authorization": f"Bearer {environ['API_XYZ_KEY']}"}
OUTPUTS = Path("responses")

def call(route, payload):
    for q in range(0, 3):
        start_time = perf_counter()
        response = requests.post(
            XYZ_URL + route, 
            headers = HEADERS,
            json = payload,
            timeout = 60
        )
        latency = perf_counter() - start_time
        if response.status_code not in (429, 502) or q == 2:
            break
        sleep(8)
    try:
        body = response.json()
    except ValueError:
        body = response.text
    return {"status": response.status_code, "latency_s": round(latency, 3), "attempts": q + 1, "body": body}

def main():
    path = argv[1] if len(argv) > 1 else "testset.json"
    tests = json.loads(Path(path).read_text(encoding="utf-8"))
    OUTPUTS.mkdir(exist_ok=True)

    for item in tests:
        q = item["question"]
        routes = {
            "context": ("/v1/context", {"query": q}),
            "generation": ("/v1/chat/completions", {"messages": [{"role": "user", "content": q}]}),
        }
        for name, (route, payload) in routes.items():
            output = OUTPUTS / f"{item['id']}_{name}.json"
            if output.exists():
                continue
            try:
                result = call(route, payload)
            except requests.RequestException as e:
                print(item["id"], name, "failed:", e)
                continue

            if result["status"] != 200:
                print(item["id"], name, "HTTP", result["status"], result["body"])
                continue
            record = {"id": item["id"], "question": q, **result}
            output.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
            print(item["id"], name, "OK", result["latency_s"], "s")

if __name__ == "__main__":
    main()