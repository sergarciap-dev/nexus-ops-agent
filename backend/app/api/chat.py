from fastapi import APIRouter, HTTPException
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field

from app.agent.graph import nexus_agent

router = APIRouter(prefix="/api/v1/chat", tags=["Agent"])


class ChatRequest(BaseModel):
    thread_id: str = Field(..., example="session-techcorp-01", description="ID de conversación para mantener memoria")
    message: str = Field(..., example="Hola, ¿cuál es el estado de mi orden ORD-1002?")


class ChatResponse(BaseModel):
    thread_id: str
    reply: str


@router.post("", response_model=ChatResponse)
async def chat_with_agent(payload: ChatRequest):
    try:
        config = {"configurable": {"thread_id": payload.thread_id}}
        result = await nexus_agent.ainvoke(
            {"messages": [HumanMessage(content=payload.message)]},
            config=config,
        )
        last_message = result["messages"][-1]
        content = last_message.content
        if isinstance(content, list):
            reply_text = "".join(block.get("text", "") for block in content if isinstance(block, dict))
        else:
            reply_text = str(content)

        return ChatResponse(thread_id=payload.thread_id, reply=reply_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent execution error: {str(e)}")
