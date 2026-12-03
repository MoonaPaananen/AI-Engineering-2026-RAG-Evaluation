from os import getenv, environ
from dotenv import load_dotenv
from pathlib import Path
from openai import AsyncOpenAI

from ragas.metrics.collections import ContextPrecision, ContextRecall, AnswerRelevancy, Faithfulness
from ragas.cache import DiskCacheBackend
from ragas.embeddings.base import embedding_factory
from ragas.embeddings import OpenAIEmbeddings
from ragas.llms import llm_factory

load_dotenv()
client = AsyncOpenAI(base_url=environ["LEHMUS_URL"], api_key=environ["LEHMUS_KEY"], timeout=300)
llm = llm_factory(environ["LEHMUS_MODEL"], client=client, temperature=0, max_tokens=4096, cache=DiskCacheBackend(cache_dir=".cache"))
embeddings = OpenAIEmbeddings(client=client, model=environ["LEHMUS_EMBED_MODEL"])

# Retrieval: Context Precision


# Retrieval: Context Recall
# Retrieval and generation: Response Relevancy

# Retrieval and generation: Faithfulness
scorer_4 = Faithfulness(llm=llm) 

# Evaluate
async def calculate(metric, **inputs): 
    try: 
        return (await metric.ascore(**inputs)).value
    except Exception as e:
        print(metric.name, "failed:", type(e).__name__, str(e)[:300])
    return None
    


async def main():
    print(f"Context Precision: {calculate(ContextPrecision(llm=llm))}")
    print(f"Context Recall: {calculate(ContextRecall(llm=llm))}")
    print(f"Response Relevancy: {calculate(AnswerRelevancy(llm=llm, embeddings=embeddings))}")
    print(f"Faithfulness Score: {calculate(Faithfulness(llm=llm))}")
