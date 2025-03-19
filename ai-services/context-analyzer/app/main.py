"""
Context Analyzer Service.

This service analyzes the context of messages to understand the conversation better.
It extracts entities, sentiment, intent, and other contextual information from messages.
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any, Union
import time

from fastapi import FastAPI, HTTPException, Request, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

# Configure logging
logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Context Analyzer",
    description="AI service for analyzing message context",
    version="0.1.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define data models
class Message(BaseModel):
    """Message data model."""
    
    id: str
    content: str
    sender_id: str
    recipient_id: str
    timestamp: int
    conversation_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class ConversationContext(BaseModel):
    """Conversation context data model."""
    
    entities: Dict[str, List[str]] = Field(default_factory=dict)
    sentiment: Dict[str, float] = Field(default_factory=dict)
    intents: List[Dict[str, Union[str, float]]] = Field(default_factory=list)
    topics: List[str] = Field(default_factory=list)
    summary: Optional[str] = None
    language: Optional[str] = None

class AnalysisRequest(BaseModel):
    """Request for context analysis."""
    
    message: Message
    conversation_history: Optional[List[Message]] = None
    options: Optional[Dict[str, Any]] = None

class AnalysisResponse(BaseModel):
    """Response from context analysis."""
    
    message_id: str
    context: ConversationContext
    processing_time: float

# Dummy function to simulate AI processing
def analyze_context(message: Message, history: Optional[List[Message]] = None) -> ConversationContext:
    """
    Analyze the context of a message.
    
    In production, this would use a machine learning model to analyze the message.
    For now, we'll use a simple rule-based approach.
    """
    # Simulate processing time
    time.sleep(0.5)
    
    # Create a simple context analysis
    context = ConversationContext(
        entities={},
        sentiment={"positive": 0.0, "negative": 0.0, "neutral": 0.0},
        intents=[],
        topics=[],
        summary=None,
        language="vi",  # Default to Vietnamese for Zalo
    )
    
    content = message.content.lower()
    
    # Very basic sentiment analysis
    if any(word in content for word in ["cảm ơn", "tốt", "hay", "thích", "vui"]):
        context.sentiment = {"positive": 0.8, "negative": 0.1, "neutral": 0.1}
    elif any(word in content for word in ["không", "tệ", "kém", "buồn", "chán"]):
        context.sentiment = {"positive": 0.1, "negative": 0.8, "neutral": 0.1}
    else:
        context.sentiment = {"positive": 0.2, "negative": 0.2, "neutral": 0.6}
    
    # Very basic intent detection
    if "?" in content or any(word in content for word in ["hỏi", "là gì", "làm sao", "thế nào"]):
        context.intents.append({"name": "question", "confidence": 0.9})
    elif any(word in content for word in ["xin chào", "chào", "hi", "hello"]):
        context.intents.append({"name": "greeting", "confidence": 0.9})
    elif any(word in content for word in ["tạm biệt", "bye", "gặp lại"]):
        context.intents.append({"name": "farewell", "confidence": 0.9})
    else:
        context.intents.append({"name": "statement", "confidence": 0.7})
    
    # Very basic topic detection
    if any(word in content for word in ["giá", "tiền", "mua", "bán"]):
        context.topics.append("commerce")
    elif any(word in content for word in ["hỗ trợ", "giúp", "vấn đề", "lỗi"]):
        context.topics.append("support")
    
    # This would be much more sophisticated in production
    return context

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "context-analyzer", "version": "0.1.0"}

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(request: AnalysisRequest, background_tasks: BackgroundTasks):
    """
    Analyze the context of a message.
    
    This endpoint takes a message and optionally its conversation history,
    then returns an analysis of the context.
    """
    start_time = time.time()
    
    logger.info(f"Received analysis request for message {request.message.id}")
    
    try:
        # Analyze the context
        context = analyze_context(
            message=request.message,
            history=request.conversation_history
        )
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        # Prepare response
        response = AnalysisResponse(
            message_id=request.message.id,
            context=context,
            processing_time=processing_time
        )
        
        # Log the result in the background to avoid blocking
        background_tasks.add_task(
            logger.info,
            f"Analysis completed for message {request.message.id} in {processing_time:.2f}s"
        )
        
        return response
    
    except Exception as e:
        logger.error(f"Error analyzing message {request.message.id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/batch-analyze")
async def batch_analyze(messages: List[AnalysisRequest]):
    """
    Analyze multiple messages in batch.
    
    This endpoint takes a list of messages and returns an analysis for each.
    """
    results = []
    
    for request in messages:
        start_time = time.time()
        
        try:
            # Analyze the context
            context = analyze_context(
                message=request.message,
                history=request.conversation_history
            )
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Prepare response
            response = AnalysisResponse(
                message_id=request.message.id,
                context=context,
                processing_time=processing_time
            )
            
            results.append(response)
            
        except Exception as e:
            logger.error(f"Error analyzing message {request.message.id}: {str(e)}")
            results.append({
                "message_id": request.message.id,
                "error": str(e)
            })
    
    return {"results": results}

if __name__ == "__main__":
    # If running directly (not through uvicorn), start the server
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port) 