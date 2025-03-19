"""
Mô hình mẫu phân tích ngữ cảnh cho Zalo AI Assistant

Đây là mô hình đơn giản sử dụng rule-based và từ khóa để phân tích ngữ cảnh
Trong môi trường thực tế, bạn nên thay thế bằng mô hình NLP/ML phù hợp
"""

import re
import json
from typing import Dict, List, Any, Optional, Tuple
import numpy as np

class ContextAnalyzerModel:
    """Mô hình phân tích ngữ cảnh đơn giản sử dụng rule-based"""

    def __init__(self, model_path: str = None):
        """
        Khởi tạo mô hình phân tích ngữ cảnh
        
        Args:
            model_path: Đường dẫn đến thư mục chứa mô hình (nếu có)
        """
        # Trong một mô hình thực, bạn sẽ load mô hình từ đường dẫn này
        self.model_path = model_path
        
        # Định nghĩa các intent cơ bản và từ khóa kích hoạt
        self.intents = {
            "greeting": ["xin chào", "chào", "hello", "hi", "hey", "good morning", "hôm nay", "chào buổi"],
            "farewell": ["tạm biệt", "bye", "goodbye", "see you", "hẹn gặp lại"],
            "thank": ["cảm ơn", "thank", "thanks", "thank you", "cám ơn", "đa tạ"],
            "query_information": ["là gì", "cho biết", "giới thiệu", "thông tin", "tìm hiểu", "ý nghĩa", "giải thích"],
            "get_weather": ["thời tiết", "nhiệt độ", "mưa", "nắng", "bão", "dự báo", "độ ẩm"],
            "get_directions": ["đường đến", "chỉ đường", "lộ trình", "đi đến", "đường tới", "bản đồ", "maps"],
            "booking": ["đặt", "giữ chỗ", "book", "đặt trước", "booking", "reservation"],
            "complaint": ["khiếu nại", "phàn nàn", "không hài lòng", "tệ", "kém", "chán", "phàn nàn"],
            "help": ["giúp", "hỗ trợ", "trợ giúp", "help", "support", "cứu"],
        }
        
        # Định nghĩa các entity cơ bản và pattern để nhận diện
        self.entity_patterns = {
            "LOCATION": [
                r"\b(Hà Nội|TP HCM|Hồ Chí Minh|Đà Nẵng|Huế|Nha Trang|Cần Thơ|Hải Phòng|Đà Lạt)\b",
                r"\b([Qq]uận|[Hh]uyện|[Pp]hường|[Xx]ã|[Tt]ỉnh|[Tt]hành phố)\s+\w+(\s+\w+)?\b"
            ],
            "DATETIME": [
                r"\b(hôm nay|ngày mai|tuần sau|tháng sau|năm sau|hôm qua|tuần trước|tháng trước)\b",
                r"\b\d{1,2}[/-]\d{1,2}(/\d{2,4})?\b",
                r"\b\d{1,2}\s+(giờ|phút|tiếng|g|h|p)\b",
                r"\b(sáng|trưa|chiều|tối|đêm)\b"
            ],
            "PERSON": [
                r"\b(anh|chị|em|cô|chú|bác|ông|bà)\s+\w+\b"
            ],
            "ORGANIZATION": [
                r"\b([Cc]ông ty|[Tt]ổ chức|[Tt]rường|[Bb]ệnh viện|[Cc]ơ quan)\s+\w+(\s+\w+)*\b"
            ],
            "SERVICE": [
                r"\b(nhà hàng|khách sạn|bệnh viện|trường học|công viên|bến xe|sân bay|nhà ga)\b"
            ],
            "MONEY": [
                r"\b\d+(\.\d+)?\s*([Tt]riệu|[Nn]ghìn|[Tt]ỷ|[Đđđ]ồng|[Vv]nd|k|đ|vnđ)\b"
            ]
        }
        
        # Từ điển cảm xúc
        self.sentiment_dict = {
            "positive": ["vui", "thích", "yêu", "tốt", "hay", "tuyệt vời", "xuất sắc", "thú vị", "hài lòng", "tuyệt", "quá đỉnh"],
            "negative": ["buồn", "ghét", "tệ", "kém", "chán", "tồi tệ", "thất vọng", "khó chịu", "không hài lòng", "phàn nàn"],
            "neutral": ["bình thường", "tạm được", "được", "ok", "ổn", "trung bình"]
        }
        
        print(f"ContextAnalyzerModel initialized. Model path: {model_path}")
        
    def analyze(self, text: str, conversation_history: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Phân tích văn bản và trả về thông tin ngữ cảnh
        
        Args:
            text: Văn bản cần phân tích
            conversation_history: Lịch sử hội thoại (optional)
            
        Returns:
            Dict chứa kết quả phân tích: intent, entities, sentiment, context
        """
        # Tiền xử lý text
        text = text.lower()
        
        # Phân tích intent
        intent, intent_confidence = self._detect_intent(text)
        
        # Phân tích entities
        entities = self._extract_entities(text)
        
        # Phân tích sentiment
        sentiment = self._analyze_sentiment(text)
        
        # Tạo thông tin context dựa trên kết quả phân tích
        context = {
            "topics": [e["type"].lower() for e in entities] if entities else ["general_inquiry"],
            "latest_user_message": text,
            "conversation_length": len(conversation_history) if conversation_history else 1
        }
        
        # Tạo suggestions nếu có entities
        suggestions = None
        if entities:
            if any(e["type"] == "LOCATION" for e in entities):
                suggestions = [
                    {"text": "Hỏi thêm thông tin về địa điểm", "confidence": 0.85},
                    {"text": "Gợi ý các hoạt động gần đó", "confidence": 0.72}
                ]
            elif any(e["type"] == "SERVICE" for e in entities):
                suggestions = [
                    {"text": "Yêu cầu thêm thông tin về dịch vụ", "confidence": 0.83},
                    {"text": "Đề xuất các lựa chọn khác", "confidence": 0.76}
                ]
        
        # Tạo kết quả trả về
        result = {
            "intent": {"name": intent, "confidence": intent_confidence},
            "entities": entities,
            "sentiment": sentiment,
            "context": context,
        }
        
        if suggestions:
            result["suggestions"] = suggestions
            
        return result
        
    def _detect_intent(self, text: str) -> Tuple[str, float]:
        """
        Phát hiện intent từ văn bản
        
        Args:
            text: Văn bản cần phân tích
            
        Returns:
            Tuple (intent_name, confidence)
        """
        max_score = 0
        detected_intent = "general_inquiry"  # intent mặc định
        
        # Duyệt qua tất cả intent và tính điểm dựa trên số từ khóa khớp
        for intent, keywords in self.intents.items():
            score = 0
            for keyword in keywords:
                if keyword in text:
                    # Từ khóa dài sẽ có trọng số cao hơn
                    score += len(keyword.split()) / 2  
            
            if score > max_score:
                max_score = score
                detected_intent = intent
        
        # Nếu không có từ khóa nào khớp, confidence sẽ thấp
        if max_score == 0:
            confidence = 0.3
        else:
            # Giới hạn confidence trong khoảng [0.4, 0.95]
            confidence = min(0.4 + (max_score * 0.1), 0.95)
            
        return detected_intent, confidence
        
    def _extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """
        Trích xuất entities từ văn bản
        
        Args:
            text: Văn bản cần phân tích
            
        Returns:
            List các entities phát hiện được
        """
        entities = []
        
        # Duyệt qua tất cả loại entity và pattern
        for entity_type, patterns in self.entity_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text)
                for match in matches:
                    entity_value = match.group(0)
                    # Tính confidence dựa trên độ dài của entity (giả định)
                    confidence = min(0.7 + (len(entity_value) * 0.02), 0.98)
                    
                    # Kiểm tra trùng lặp trước khi thêm
                    is_duplicate = False
                    for e in entities:
                        if e["value"] == entity_value and e["type"] == entity_type:
                            is_duplicate = True
                            break
                            
                    if not is_duplicate:
                        entities.append({
                            "type": entity_type,
                            "value": entity_value,
                            "confidence": confidence
                        })
        
        return entities
        
    def _analyze_sentiment(self, text: str) -> Dict[str, str]:
        """
        Phân tích cảm xúc từ văn bản
        
        Args:
            text: Văn bản cần phân tích
            
        Returns:
            Dict chứa thông tin sentiment
        """
        # Đếm số từ khóa cảm xúc có trong văn bản
        positive_score = 0
        negative_score = 0
        neutral_score = 0
        
        for word in self.sentiment_dict["positive"]:
            if word in text:
                positive_score += 1
                
        for word in self.sentiment_dict["negative"]:
            if word in text:
                negative_score += 1
                
        for word in self.sentiment_dict["neutral"]:
            if word in text:
                neutral_score += 1
        
        # Xác định sentiment dựa trên điểm số
        if positive_score > negative_score and positive_score > neutral_score:
            sentiment = "positive"
        elif negative_score > positive_score and negative_score > neutral_score:
            sentiment = "negative"
        else:
            sentiment = "neutral"
            
        return {"overall": sentiment}

# Sử dụng mô hình
if __name__ == "__main__":
    model = ContextAnalyzerModel(model_path="models/")
    
    # Thử nghiệm với một số câu
    test_texts = [
        "Xin chào, cho mình hỏi thời tiết hôm nay ở Hà Nội thế nào?",
        "Làm thế nào để đi từ Quận 1 đến sân bay Tân Sơn Nhất?",
        "Mình muốn đặt một bàn tại nhà hàng vào lúc 7 giờ tối mai",
        "Cảm ơn bạn rất nhiều về thông tin!",
        "Dịch vụ của các bạn thật tệ, tôi không hài lòng chút nào"
    ]
    
    for text in test_texts:
        result = model.analyze(text)
        print(f"\nText: {text}")
        print(f"Intent: {result['intent']['name']} (confidence: {result['intent']['confidence']:.2f})")
        print(f"Entities: {json.dumps(result['entities'], ensure_ascii=False)}")
        print(f"Sentiment: {result['sentiment']['overall']}")
        if "suggestions" in result:
            print(f"Suggestions: {json.dumps(result['suggestions'], ensure_ascii=False)}") 