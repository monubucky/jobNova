import asyncio
import sys

if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI
from agent import run_job_source_agent

app = FastAPI()

@app.post("/job-source")
async def job_source(linkedin_url: str):
    return await run_job_source_agent(linkedin_url)
