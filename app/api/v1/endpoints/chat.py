from fastapi import APIRouter, Depends, HTTPException
from app.schemas.chat import ChatRequest, ChatResponse
from app.agents.llm_agent import AgentOrchestrator

router = APIRouter()

# Dependency to get a fresh orchestrator
def get_agent_orchestrator():
    return AgentOrchestrator()

@router.post("/", response_model=ChatResponse)
async def chat_with_agent(
    request: ChatRequest,
    agent: AgentOrchestrator = Depends(get_agent_orchestrator)
):
    """
    Main endpoint for AI interaction.
    Accepts natural language, determines intent, calls tools, scores data, and formats a response.
    """
    try:
        response = await agent.process_query(request.message)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
