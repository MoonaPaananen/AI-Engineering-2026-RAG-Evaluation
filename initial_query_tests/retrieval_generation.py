import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("API_XYZ_URL").rstrip("/") + "/v1",
    api_key=os.getenv("API_XYZ"),
    max_retries=0
)

response = client.chat.completions.create(
    model="rag",
    messages=[{"role": "user", "content": "What is WOLF?"}],
)

print(response.choices[0].message.content)