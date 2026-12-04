import asyncio
import json
import pandas as pd
from os import environ
from dotenv import load_dotenv
from pathlib import Path
from openai import AsyncOpenAI

from ragas.metrics.collections import ContextPrecision, ContextRecall, AnswerRelevancy, Faithfulness, FactualCorrectness
from ragas.cache import DiskCacheBackend
from ragas.embeddings import OpenAIEmbeddings
from ragas.llms import llm_factory

LIMIT = 55

def read(item_id, name):
    path = Path("responses") / f"{item_id}_{name}.json"
    return json.loads(path.read_text(encoding="utf-8"))["body"]

async def calculate(metric, **inputs): 
    try: 
        return (await metric.ascore(**inputs)).value
    except Exception as e:
        print(metric.name, "failed:", type(e).__name__, str(e)[:300])
    return None

async def main():
    load_dotenv()

    limit = asyncio.Semaphore(4)
    client = AsyncOpenAI(base_url=environ["LEHMUS_URL"], api_key=environ["LEHMUS_KEY"], timeout=300)
    llm = llm_factory(environ["LEHMUS_MODEL"], client=client, temperature=0, max_tokens=4096, cache=DiskCacheBackend(cache_dir=".cache"))
    embeddings = OpenAIEmbeddings(client=client, model=environ["LEHMUS_EMBED_MODEL"])
    tests = json.loads(Path("testset.json").read_text(encoding="utf-8"))  #change path name
    tests = [item for item in tests if item.get("type") == "multi_hop" or item.get("type") == "single_hop"][:LIMIT]

    precision = ContextPrecision(llm=llm)
    recall = ContextRecall(llm=llm)
    faithfulness = Faithfulness(llm=llm)
    relevancy = AnswerRelevancy(llm=llm, embeddings=embeddings, strictness=1)
    correctness = FactualCorrectness(llm=llm)

    async def evaluate(item):
        async with limit: 
            q = item["question"]
            ref = item["reference"]
            context = [c["text"] for c in read(item["id"], "context")["contexts"]]
            answer = read(item["id"], "generation")["choices"][0]["message"]["content"]
            row = {"id": item["id"], "type": item.get("type", "")}
            row["context_precision"] = await calculate(precision, user_input=q, reference=ref, retrieved_contexts=context)
            row["context_recall"] = await calculate(recall, user_input=q, retrieved_contexts=context, reference=ref)
            row["faithfulness"] = await calculate(faithfulness, user_input=q, response=answer, retrieved_contexts=context)
            row["answer_relevancy"] = await calculate(relevancy, user_input=q, response=answer)
            row["factual_correctness"] = await calculate(correctness, response=answer, reference=ref)
        return row
    
    results = await asyncio.gather(
        *(evaluate(item) for item in tests)
    )

    table = pd.DataFrame(results)
    table = table.round(3)
    table.to_csv("results.csv", index=False)

    print("\nResults:\n", table)
    print("\nMean:\n", table.drop(columns=["id", "type"]).mean().round(3))


if __name__ == "__main__":
    asyncio.run(main())