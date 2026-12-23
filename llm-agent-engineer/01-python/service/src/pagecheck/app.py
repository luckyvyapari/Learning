import asyncio
import hmac
import os

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, HttpUrl

app = FastAPI()


class CheckRequest(BaseModel):
    url: HttpUrl


class CheckResult(BaseModel):
    url: str
    ok: bool


def require_token(authorization: str = Header(default="")) -> None:
    token = os.getenv("API_TOKEN", "")
    if not token:
        raise HTTPException(503, "Service unavailable")  # fail closed
    if not hmac.compare_digest(authorization.encode(), f"Bearer {token}".encode()):
        raise HTTPException(401, "Invalid token")


async def run_check(url: str) -> bool:
    await asyncio.sleep(0)  # real work goes here
    return True


@app.post("/check", dependencies=[Depends(require_token)])
async def check(body: CheckRequest) -> CheckResult:
    try:
        ok = await asyncio.wait_for(run_check(str(body.url)), timeout=30)
    except TimeoutError:
        raise HTTPException(504, "Check took too long")
    return CheckResult(url=str(body.url), ok=ok)
