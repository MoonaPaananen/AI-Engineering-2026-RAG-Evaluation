import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("API_XYZ_URL").rstrip("/") + "/v1",
    api_key=os.getenv("API_XYZ_KEY"),
    max_retries=0
)

response = client.chat.completions.create(
    model="rag",
    messages=[{"role": "user", "content": "What is the weather in New York 3.3.2010?"}],
)

print(response.choices[0].message.content)