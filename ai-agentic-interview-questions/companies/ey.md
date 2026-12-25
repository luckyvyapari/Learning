# EY

## Senior GenAI Engineer (3-6 years)

Posted on LinkedIn by vaibhav sable.

### Round 1: Technical

**1. REST API methods**

GET read, POST create, PUT replace, PATCH partial update, DELETE remove. GET, PUT and DELETE are idempotent; POST is not by default.

**2. FastAPI vs Flask**

FastAPI: ASGI, async, Pydantic validation, dependency injection, OpenAPI docs. Flask: minimal WSGI, mature, flexible. FastAPI fits streaming model APIs.

**3. How Python decorators work**

A function that wraps another to add behaviour (logging, auth, retry). Use `functools.wraps`.

**4. Managing API keys and secrets**

Environment variables or a secret manager, never in the repository or prompts, separate keys per environment, rotation, least privilege, secret scanning.

**5. Authentication and authorization for a GenAI API**

OAuth2 or JWT authentication, role-based authorization, input validation with Pydantic, rate and token limits, CORS, HTTPS, secrets outside code, audit logs.

**6. Design a resume-matching and ranking system**

Parse resumes and jobs into structured fields, hard filters (location, required skills), hybrid retrieval, rerank, explain each score, test for bias, keep a human decision.

### Round 2: Technical and behavioural

**1. LangChain vs LangGraph**

LangChain: model, tool and retriever integrations, and a standard agent. LangGraph: explicit state graph with branches, loops, checkpoints and human approval. Current LangChain agents run on LangGraph.

**2. Updating documents in a vector database**

Stable document and chunk IDs, content hashes, change events or scheduled sync, upsert changed chunks, delete removed ones. Version the index and embedding model; changing the model means re-embedding everything into a new index, then switching.

**3. RAG pipeline architecture and evaluation**

Retrieval: Recall@k, Precision@k, MRR, nDCG. Answer: faithfulness, answer relevance, correctness against a reference. Also latency and cost. Use RAGAS or a custom LLM judge, calibrated against human labels.

**4. Agentic AI implementation and framework selection**

Semantic Kernel is Microsoft's SDK, strong for .NET and Azure shops; Microsoft now directs new agent work to Microsoft Agent Framework. Choose by language, team and need for explicit control. Also know CrewAI (role-based crews) and AutoGen.

**5. Python: remove duplicates from a list**

```python
def split_even_odd(nums):
    return [n for n in nums if n % 2 == 0], [n for n in nums if n % 2]

def is_prime(n):
    if n < 2:
        return False
    return all(n % d for d in range(2, int(n ** 0.5) + 1))

def dedupe(items):  # keeps order; items must be hashable
    return list(dict.fromkeys(items))
```
