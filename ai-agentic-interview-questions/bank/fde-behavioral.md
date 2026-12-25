# Forward Deployed Engineer and behavioural questions

Behavioural answers must come from the user's real experience. Give the structure; never invent the story.

**Explain transformers to a CTO, then to an ML engineer.**
CTO: "It reads all the words together and learns which matter to each other; here is what that means for your cost and risk." Engineer: self-attention, multi-head, positional encoding, complexity.

**Prompting, RAG or fine-tuning for a customer?**
Prompting first. RAG if the gap is knowledge. Fine-tune if the gap is behaviour and an eval set proves prompting is not enough.

**The customer insists on fine-tuning but RAG fits.**
Ask what they expect fine-tuning to fix. Show both on their data with agreed metrics, cost and update effort. Let results decide; do not argue.

**"Your model hallucinates constantly. Fix it."**
Collect real failing examples, classify (retrieval, data, prompt, model), fix the biggest class, measure, report. Set expectations: reduce and detect, not eliminate.

**An executive says "we want to use AI" with no use case.**
Ask about painful workflows, volume, cost of errors, data access and who will use it. Pick one narrow, measurable pilot and define success.

**Turn ambiguous requirements into a solution.**
Restate the problem, name the user and success metric, list assumptions, build a small baseline, show it, iterate.

**"What is the ROI? Justify the cost."**
ROI = (value of time saved, errors avoided, revenue) minus (build, model, infrastructure, maintenance). Use the customer's numbers, show a range and the assumption that matters most.

**Present architectural trade-offs to stakeholders.**
Two or three options with cost, time, risk and quality; recommend one; say what would change your choice.

**System design debugging with "requests are failing".**
Scope (who, when, how often), list failure domains, say which data would separate them, test, change hypothesis when evidence disagrees.

**How do FDEs answer design questions?**
Define the problem, give a baseline, structure, go deep, cover production, summarize.

## Behavioural

- Walk through your current GenAI project and your own contribution.
- A challenging AI project and how you solved the hardest part.
- An ML system you deployed that did not work as expected.
- How you debug complex technical problems.
- Turning customer feedback into a durable product fix.
- Why this company, why FDE.
- Short-term and long-term goals.

Use STAR: situation, task, action, result. Prepare 3 stories with numbers you can defend. Be ready to draw your architecture on paper and defend every box ("why this, why not that"), and say what breaks with 10,000 users.

## HR

Current and expected compensation, notice period, joining date: the user's own facts. Research the market range first.

## Portfolio advice seen in posts

One shipped AI workflow with real users, one written postmortem, one eval set plus prompts you can demo live. Ask the employer: "Do FDEs ship code into the product?"
