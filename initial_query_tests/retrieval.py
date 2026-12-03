import os
import requests
from dotenv import load_dotenv

load_dotenv()

response = requests.post(
    os.getenv("API_XYZ_URL").rstrip("/") + "/v1/context",
    headers={"Authorization": f"Bearer {os.getenv('API_XYZ_KEY')}"},
    json={"query": "What is attention?"},  # note: "query", not "messages"
    timeout=60,
)
print(response.status_code)
print(response.text)
print(response.model_dump_json(indent=2))