"""Low-code page: describe an agent, check its spec, run it."""

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from .agent import AgentSpec, explain, run_agent
from .llm import OllamaPlanner, build_with_llm

app = FastAPI(title="Agent builder (learning example)")

PAGE = """<!doctype html><meta charset=utf-8><title>Agent builder</title>
<h3>1. Describe the agent</h3><textarea id=p rows=3 cols=80>Make an agent that calculates GST on a sale.</textarea>
<br><button onclick=build()>Build</button>
<h3>2. Check or edit the spec</h3><textarea id=s rows=8 cols=80></textarea>
<h3>3. Give it a task</h3><textarea id=t rows=3 cols=80></textarea><br><button onclick=run()>Run</button>
<pre id=o></pre>
<script>
const post=async(u,b)=>{o.textContent='Working...';const r=await fetch(u,{method:'POST',
headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});const d=await r.json();
if(!r.ok){o.textContent=JSON.stringify(d);throw 0}return d};
async function build(){s.value=JSON.stringify(await post('/agents/build',{prompt:p.value}),null,2);o.textContent=''}
async function run(){const d=await post('/agents/run',{spec:JSON.parse(s.value),task:t.value});o.textContent=d.explanation}
</script>"""


class BuildRequest(BaseModel):
    prompt: str


class RunRequest(BaseModel):
    spec: AgentSpec
    task: str


@app.get("/", response_class=HTMLResponse)
def page() -> str:
    return PAGE


@app.post("/agents/build")
def build(body: BuildRequest) -> AgentSpec:
    try:
        return build_with_llm(body.prompt)
    except (ValueError, OSError) as error:
        raise HTTPException(422, f"Could not build an agent: {error}") from error


@app.post("/agents/run")
def run(body: RunRequest) -> dict[str, object]:
    trace = run_agent(body.spec, body.task, OllamaPlanner())
    return {"trace": trace.model_dump(), "explanation": explain(trace)}
