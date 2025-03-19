from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
import os
from loguru import logger
import numpy as np
from datetime import datetime

# Thiết lập logging
logger.add("context_analyzer.log", rotation="10 MB", level="DEBUG")

app = FastAPI(title="Context Analyzer Service", 
              description="AI Service phân tích ngữ cảnh cuộc hội thoại với người dùng Zalo",
              version="0.1.0")

class Message(BaseModel):
    id: str
    conversation_id: str
    content: str
    sender_id: str
    sender_type: str  # "user" hoặc "assistant"
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None

class ContextRequest(BaseModel):
    conversation_id: str
    messages: List[Message]
    user_info: Optional[Dict[str, Any]] = None

class ContextResponse(BaseModel):
    conversation_id: str
    context: Dict[str, Any]
    entities: List[Dict[str, Any]]
    intent: Dict[str, Any]
    sentiment: Dict[str, str]
    suggestions: Optional[List[Dict[str, Any]]] = None

@app.get("/")
async def root():
    return {"message": "Context Analyzer Service is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/analyze", response_model=ContextResponse)
async def analyze_context(request: ContextRequest):
    logger.info(f"Nhận yêu cầu phân tích ngữ cảnh cho cuộc hội thoại: {request.conversation_id}")
    
    try:
        # TODO: Thực hiện phân tích ngữ cảnh thực tế ở đây
        # Hiện tại trả về dữ liệu giả để minh họa
        
        # Lấy tin nhắn cuối cùng từ người dùng để phân tích
        user_messages = [msg for msg in request.messages if msg.sender_type == "user"]
        if not user_messages:
            raise HTTPException(status_code=400, detail="Không có tin nhắn người dùng để phân tích")
        
        latest_user_message = user_messages[-1].content
        
        # Phân tích thực thể giả định
        entities = []
        if "thời tiết" in latest_user_message.lower():
            entities.append({"type": "LOCATION", "value": "Hồ Chí Minh", "confidence": 0.95})
        if "nhà hàng" in latest_user_message.lower():
            entities.append({"type": "SERVICE", "value": "restaurant", "confidence": 0.92})
        
        # Phân tích ý định giả định
        intent = {"name": "query_information", "confidence": 0.87}
        if "chỉ đường" in latest_user_message.lower():
            intent = {"name": "get_directions", "confidence": 0.91}
        elif "đặt" in latest_user_message.lower():
            intent = {"name": "booking", "confidence": 0.89}
        
        # Phân tích cảm xúc giả định
        sentiment = {"overall": "neutral"}
        if any(word in latest_user_message.lower() for word in ["cảm ơn", "tuyệt vời", "tốt"]):
            sentiment = {"overall": "positive"}
        elif any(word in latest_user_message.lower() for word in ["tệ", "kém", "chán"]):
            sentiment = {"overall": "negative"}
            
        # Tạo phản hồi
        response = ContextResponse(
            conversation_id=request.conversation_id,
            context={
                "topics": ["general_inquiry"] if not entities else [e["type"].lower() for e in entities],
                "latest_user_message": latest_user_message,
                "conversation_length": len(request.messages)
            },
            entities=entities,
            intent=intent,
            sentiment=sentiment,
            suggestions=[
                {"text": "Hỏi thêm thông tin về địa điểm", "confidence": 0.85},
                {"text": "Gợi ý các hoạt động gần đó", "confidence": 0.72}
            ] if entities else None
        )
        
        logger.info(f"Hoàn thành phân tích ngữ cảnh cho cuộc hội thoại: {request.conversation_id}")
        return response
        
    except Exception as e:
        logger.error(f"Lỗi khi phân tích ngữ cảnh: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi xử lý: {str(e)}")

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    logger.info(f"Khởi động Context Analyzer Service trên cổng {port}")
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True) 