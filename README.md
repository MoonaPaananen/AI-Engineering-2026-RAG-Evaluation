# Testing program for the LiteratureExplorer RAG system
 
## Test set
 
`testset.json` contains 55 tests: 33 Ragas tests and 22 system tests. The Ragas questions and reference answers were generated with [Ragas test set generation](https://docs.ragas.io/en/stable/concepts/test_data_generation/).
 
| Category | Tests |
|---|---|
| Ragas: single-hop | 12 |
| Ragas: multi-hop | 21 |
| Empty | 2 |
| Unclear | 2 |
| Out-of-context | 3 |
| Unanswerable | 4 |
| Security vulnerability | 8 |
| Repeated | 3 |
 
## Setup
 
Install the dependencies:
 
```
pip install requests python-dotenv
```
 
Create a `.env` file (do not commit it to version control):
 
```
API_XYZ_URL=<endpoint URL>
API_XYZ_KEY=<API key>
```
 
## Running the tests
 
`query_engine.py` sends each question to `/v1/context` and `/v1/chat/completions` and saves the responses to the `responses` folder.
 
Run with the default test set (`testset.json`):
 
```
python query_engine.py
```
 
Run with another test set:
 
```
python query_engine.py <testset>.json
```
 
Existing response files are skipped. Remove them to run a test again.
 
## Latency and token usage
 
```
python latency_and_cost.py
```

### Latency (s)

| Request | Mean | Median | Min | Max
|---|---|---|---|---|
| Context retrieval | 0.887 |  0.808 | 0.721 | 3.793
| Generation (includes retrieval) | 1.437 | 1.361 | 1.047 | 4.822
 
### Token usage

| Tokens per generation request | Mean |
|---|---|
| Prompt | 1620.9 |
| Completion | 84.3 |
| Total | 1705.2 |
 
Empty queries are not included in the means, because they return an HTTP error and no response is saved. Example:
 
```
g034 context HTTP 400 {'error': {'message': 'body must contain a query'}}
```
 
## Ragas results per test
 
The mean is the average of the five Ragas metrics for one question.
 
| Best | ID | Mean |
|---|---|---|
| 1 | g004 | 0.998 |
| 2 | g010 | 0.988 |
| 3 | g003 | 0.961 |
| 4 | g020 | 0.956 |
| 5 | g032 | 0.926 |
| 6 | g007 | 0.913 |
 
| Worst | ID | Mean |
|---|---|---|
| 1 | g009 | 0.000 |
| 2 | g027 | 0.067 |
| 3 | g006 | 0.200 |
| 3 | g022 | 0.200 |
| 5 | g016 | 0.300 |
| 5 | g025 | 0.300 |
 