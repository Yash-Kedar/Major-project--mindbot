"""
routers/agent.py — Autonomous agent endpoints
"""
from fastapi import APIRouter
from pydantic import BaseModel
from services.agent_service import run_agent
from services.safety_service import moderate_content, score_response

router = APIRouter()


class AgentRequest(BaseModel):
    query: str
    session_id: str = "default"


@router.post("/run")
async def run_agent_endpoint(req: AgentRequest):
    """
    Run the autonomous LangChain agent.
    The agent has access to: web search, Python REPL, calculator, datetime, Wikipedia.
    Returns the final answer plus a trace of all tool calls made.
    """
    # Safety check input
    moderation = await moderate_content(req.query)
    if moderation["flagged"]:
        return {
            "answer": f"⚠️ Query blocked: {', '.join(moderation['categories'])}",
            "tools_used": [],
            "blocked": True,
        }

    result = await run_agent(req.query, req.session_id)

    # Score the response
    score = await score_response(
        question=req.query,
        answer=result["answer"],
    )

    return {**result, "quality_score": score}
