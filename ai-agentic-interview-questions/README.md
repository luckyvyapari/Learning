# AI and agentic interview questions

253 unique questions with answers. All sorted by section: [by-section.md](by-section.md).

Collected from LinkedIn posts. Company reports are second-hand and not verified. Answers were written or summarised for study and are not checked against official docs.

## By company

| File | Roles | Questions |
|---|---|---|
| [Accenture](companies/accenture.md) | GenAI Engineer (3-5 years); AI/ML Engineer (3+ years); AI/ML Engineer | 47 |
| [Capgemini](companies/capgemini.md) | Agentic AI Developer; Generative AI Developer (3+ years) | 30 |
| [Capital One](companies/capital-one.md) | AI Engineer (3+ years) | 16 |
| [Cognizant](companies/cognizant.md) | Full Stack AI Engineer (0-2 years) | 18 |
| [Cohere](companies/cohere.md) | Forward Deployed Engineer | 5 |
| [Company Not Named](companies/company-not-named.md) | AI Engineer (18 questions) | 18 |
| [Deloitte](companies/deloitte.md) | Agentic AI Engineer; AI/ML Engineer | 34 |
| [EY](companies/ey.md) | Senior GenAI Engineer (3-6 years) | 11 |
| [HSBC](companies/hsbc.md) | Data/AI Engineer (3+ years) | 15 |
| [Infosys](companies/infosys.md) | AI Engineer (3+ years) | 11 |
| [KPMG](companies/kpmg.md) | Gen AI Engineer (0-2 years); AI Engineer (3+ years; topics only, full list in carousel) | 21 |
| [Mistral AI](companies/mistral-ai.md) | Software Engineer (April 2026) | 5 |
| [Quantumloopai](companies/quantumloopai.md) | Video interview | 2 |
| [Tcs](companies/tcs.md) | Agentic AI Engineer; Prime AI/ML profile (fresher) | 25 |
| [Tech Mahindra](companies/tech-mahindra.md) | AI/GenAI Lead Developer | 18 |
| [Tiger Analytics](companies/tiger-analytics.md) | AI Engineer (3-5 years) | 14 |
| [Walmart](companies/walmart.md) | Agentic AI Engineer; Agentic AI Engineer (3 rounds, second report) | 31 |

## Question lists

| File | Roles | Questions |
|---|---|---|
| [Advanced Rag](lists/advanced-rag.md) | 15 advanced RAG questions | 15 |
| [Ai Engineer Interviews 3 Months](lists/ai-engineer-interviews-3-months.md) | Areas asked across several interviews | 12 |
| [Ai Engineering 50](lists/ai-engineering-50.md) | 50 AI engineering questions | 50 |
| [Forward Deployed Engineer](lists/forward-deployed-engineer.md) | 20 FDE questions; 12 FDE practice challenges (not verified interview questions) | 32 |
| [Rag Failure Scenarios](lists/rag-failure-scenarios.md) | 5 RAG failure scenarios | 5 |
| [Screening Questions](lists/screening-questions.md) | Questions interviewers say they ask | 3 |

## Add more

Run `/ai-interview-collect` in Claude Code. By hand: add a block to `data/sets.txt`, add any new answer to `bank/extra.md`, then run `python3 build.py`.

Do not edit `companies/`, `lists/`, `by-section.md` or this file by hand. The script overwrites them.

## For agents

- [SEARCH.md](SEARCH.md): how to find new questions and which searches work.
- [skills/](skills/): the collector and mock-interview skills; `sh skills/install.sh` installs them.
- [scripts/search_urls.py](scripts/search_urls.py): builds the search links.
