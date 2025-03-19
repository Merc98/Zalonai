from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
import os
from loguru import logger
from datetime import datetime
import random

# Thiết lập logging
logger.add("response_generator.log", rotation="10 MB", level="DEBUG")

app = FastAPI(title="Response Generator Service", 
              description="AI Service tạo phản hồi cho người dùng Zalo dựa trên phân tích ngữ cảnh",
              version="0.1.0")

class Message(BaseModel):
    id: str
    conversation_id: str
    content: str
    sender_id: str
    sender_type: str
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None

class ContextInfo(BaseModel):
    conversation_id: str
    context: Dict[str, Any]
    entities: List[Dict[str, Any]]
    intent: Dict[str, Any]
    sentiment: Dict[str, str]
    suggestions: Optional[List[Dict[str, Any]]] = None

class GenerateRequest(BaseModel):
    conversation_id: str
    messages: List[Message]
    context_info: ContextInfo
    user_info: Optional[Dict[str, Any]] = None
    max_tokens: Optional[int] = 200

class GenerateResponse(BaseModel):
    conversation_id: str
    response: str
    confidence: float
    alternatives: Optional[List[Dict[str, Any]]] = None
    metadata: Optional[Dict[str, Any]] = None

@app.get("/")
async def root():
    return {"message": "Response Generator Service is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/generate", response_model=GenerateResponse)
async def generate_response(request: GenerateRequest):
    logger.info(f"Nhận yêu cầu tạo phản hồi cho cuộc hội thoại: {request.conversation_id}")
    
    try:
        # Trích xuất thông tin từ ngữ cảnh
        intent = request.context_info.intent["name"]
        entities = request.context_info.entities
        sentiment = request.context_info.sentiment["overall"]
        
        # Lấy tin nhắn cuối cùng từ người dùng
        user_messages = [msg for msg in request.messages if msg.sender_type == "user"]
        if not user_messages:
            raise HTTPException(status_code=400, detail="Không có tin nhắn người dùng để phân tích")
        
        latest_user_message = user_messages[-1].content
        
        # TODO: Thực hiện sinh câu trả lời thực tế với mô hình AI
        # Hiện tại sử dụng mẫu câu đơn giản để minh họa
        
        response_text = ""
        confidence = 0.0
        alternatives = []
        
        # Sinh câu trả lời dựa trên ý định
        if intent == "query_information":
            if any(entity["type"] == "LOCATION" for entity in entities):
                location = next((entity["value"] for entity in entities if entity["type"] == "LOCATION"), "địa điểm")
                response_text = f"Dựa trên tìm kiếm của bạn về {location}, đây là một số thông tin bạn có thể quan tâm..."
                alternatives = [
                    {"text": f"Tôi có thể cung cấp thêm chi tiết về {location} nếu bạn cần.", "confidence": 0.85},
                    {"text": f"Bạn có muốn biết thêm về các địa điểm gần {location} không?", "confidence": 0.75}
                ]
            else:
                response_text = "Tôi có thể cung cấp thông tin bạn đang tìm kiếm. Bạn có thể nêu rõ hơn không?"
            confidence = 0.88
            
        elif intent == "get_directions":
            location = next((entity["value"] for entity in entities if entity["type"] == "LOCATION"), "địa điểm")
            response_text = f"Để đến {location}, bạn có thể đi theo hướng sau..."
            alternatives = [
                {"text": f"Tôi đã gửi cho bạn bản đồ đến {location}.", "confidence": 0.82},
                {"text": f"Bạn muốn đi đến {location} bằng phương tiện gì?", "confidence": 0.78}
            ]
            confidence = 0.92
            
        elif intent == "booking":
            service_type = next((entity["value"] for entity in entities if entity["type"] == "SERVICE"), "dịch vụ")
            response_text = f"Tôi có thể giúp bạn đặt {service_type}. Bạn muốn đặt cho bao nhiêu người và vào thời gian nào?"
            alternatives = [
                {"text": f"Bạn có yêu cầu đặc biệt khi đặt {service_type} không?", "confidence": 0.80},
                {"text": f"Tôi cần thêm thông tin để đặt {service_type} cho bạn.", "confidence": 0.75}
            ]
            confidence = 0.85
            
        else:
            # Phản hồi mặc định nếu không xác định được ý định rõ ràng
            friendly_responses = [
                "Tôi có thể giúp gì cho bạn?",
                "Bạn cần tôi hỗ trợ điều gì?",
                "Tôi đang lắng nghe. Bạn muốn biết thêm về điều gì?"
            ]
            response_text = random.choice(friendly_responses)
            confidence = 0.70
            
        # Điều chỉnh giọng điệu dựa trên cảm xúc người dùng
        if sentiment == "negative":
            response_text = "Tôi xin lỗi vì trải nghiệm không tốt. " + response_text
            confidence *= 0.9  # Giảm độ tin cậy khi người dùng có cảm xúc tiêu cực
            
        # Tạo phản hồi
        response = GenerateResponse(
            conversation_id=request.conversation_id,
            response=response_text,
            confidence=confidence,
            alternatives=alternatives,
            metadata={
                "intent_matched": intent,
                "entities_used": [e["type"] for e in entities],
                "temperature": 0.7,  # Giả lập tham số nhiệt độ của mô hình
                "model_version": "zalo-assistant-gpt-1.0"  # Giả lập phiên bản mô hình
            }
        )
        
        logger.info(f"Hoàn thành tạo phản hồi cho cuộc hội thoại: {request.conversation_id}")
        return response
        
    except Exception as e:
        logger.error(f"Lỗi khi tạo phản hồi: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi xử lý: {str(e)}")

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8001))
    logger.info(f"Khởi động Response Generator Service trên cổng {port}")
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True) 