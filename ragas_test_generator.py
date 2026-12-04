import httpx2
from openai import DefaultAsyncHttpxClient
import argparse
import json
import random
from os import environ
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from pypdf import PdfReader
from rapidfuzz import fuzz
from ragas.cache import DiskCacheBackend
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.llms import LangchainLLMWrapper
from ragas.run_config import RunConfig
from ragas.testset import TestsetGenerator
from ragas.testset.synthesizers import (
    MultiHopSpecificQuerySynthesizer,
    SingleHopSpecificQuerySynthesizer,
)
from ragas.testset.persona import PersonaList
def find_persona(self, key):
    """Match persona names while ignoring extra spaces and letter case."""
    for persona in self.personas:
        if persona.name.strip().lower() == key.strip().lower():
            return persona
    raise KeyError(f"No persona found with name '{key}'")

PersonaList.__getitem__ = find_persona

def load_papers(folder, n_docs, max_pages, seed):
    files = sorted(Path(folder).rglob("*.pdf"))
    if not files:
        raise SystemExit(f"No PDF files found in {folder}")
    random.seed(seed)
    docs = []
    for path in random.sample(files, min(n_docs, len(files))):
        try:
            pages = PdfReader(path).pages[:max_pages]
            text = "\n".join(page.extract_text() or "" for page in pages)
        except Exception as e:
            print("Skipping", path.name, e)
            continue
        text = text.encode("utf-8", "ignore").decode("utf-8")
        docs.append(Document(page_content=text, metadata={"source": path.name}))
        print("Loaded", path.name)
    return docs


def find_sources(contexts, docs):
    sources = []
    for context in contexts:
        if context.startswith("<") and "-hop>" in context[:10]:
            context = context.split(">", 1)[1]
        snippet = context.strip()[:500]
        best = max(docs, key=lambda d: fuzz.partial_ratio(snippet, d.page_content))
        if best.metadata["source"] not in sources:
            sources.append(best.metadata["source"])
    return sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--papers", default="papers", help="folder with PDF files")
    parser.add_argument("--docs", type=int, default=20, help="number of papers to sample")
    parser.add_argument("--max-pages", type=int, default=12, help="pages read per paper")
    parser.add_argument("--size", type=int, default=40, help="number of questions")
    parser.add_argument("--multi", type=float, default=0.35, help="share of multi-hop")
    parser.add_argument("--seed", type=int, default=42, help="seed for paper sampling")
    parser.add_argument("--out", default="testset_generated.json")
    args = parser.parse_args()

    if Path(args.out).exists():
        raise SystemExit(f"{args.out} already exists, not overwriting it")

    load_dotenv()
    connection = {"base_url": environ["LEHMUS_URL"], "api_key": environ["LEHMUS_KEY"]}

    connection["http_async_client"] = DefaultAsyncHttpxClient(
        limits=httpx2.Limits(max_keepalive_connections=0, max_connections=10)
    )
    connection["max_retries"] = 6

    llm = LangchainLLMWrapper(
        ChatOpenAI(model=environ["LEHMUS_MODEL"], temperature=0, **connection),
        cache=DiskCacheBackend(cache_dir=".cache"),
    )
    embeddings = LangchainEmbeddingsWrapper(
        OpenAIEmbeddings(
            model=environ["LEHMUS_EMBED_MODEL"],
            check_embedding_ctx_length=False, 
            **connection,
        )
    )

    docs = load_papers(args.papers, args.docs, args.max_pages, args.seed)
    generator = TestsetGenerator(llm=llm, embedding_model=embeddings)
    distribution = [
        (SingleHopSpecificQuerySynthesizer(llm=llm), 1 - args.multi),
        (MultiHopSpecificQuerySynthesizer(llm=llm), args.multi),
    ]

    testset = generator.generate_with_langchain_docs(
        docs,
        testset_size=args.size,
        query_distribution=distribution,
        run_config=RunConfig(max_workers=4, timeout=300),
    )

    rows = []
    for i, sample in enumerate(testset.to_list(), start=1):
        contexts = sample.get("reference_contexts") or []
        rows.append({
            "id": f"g{i:03d}",
            "type": "multi_hop" if "multi_hop" in sample["synthesizer_name"] else "single_hop",
            "question": sample["user_input"],
            "reference": sample["reference"],
            "source": find_sources(contexts, docs),
            "reference_contexts": contexts,  # for manual review
        })

    Path(args.out).write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(rows)} questions to {args.out}")


if __name__ == "__main__":
    main()
