"""
Mô hình mẫu tạo phản hồi cho Zalo AI Assistant

Đây là mô hình đơn giản sử dụng template-based + rule-based để tạo phản hồi
Trong môi trường thực tế, bạn nên thay thế bằng mô hình NLG/LLM phù hợp
"""

import json
import random
from typing import Dict, List, Any, Optional, Tuple
import re

class ResponseGeneratorModel:
    """Mô hình tạo phản hồi đơn giản sử dụng template"""

    def __init__(self, model_path: str = None):
        """
        Khởi tạo mô hình sinh phản hồi
        
        Args:
            model_path: Đường dẫn đến thư mục chứa mô hình (nếu có)
        """
        # Trong một mô hình thực, bạn sẽ load mô hình từ đường dẫn này
        self.model_path = model_path
        
        # Tải các template phản hồi
        self.response_templates = self._load_templates()
        
        # Từ vựng lịch sự và thân thiện
        self.polite_phrases = [
            "Dạ", "Vâng", "Mình", "Bạn", "Ạ", "Nhé"
        ]
        
        print(f"ResponseGeneratorModel initialized. Model path: {model_path}")
        
    def _load_templates(self) -> Dict[str, List[str]]:
        """
        Load các template phản hồi theo intent
        
        Returns:
            Dict chứa các template theo intent
        """
        # Trong thực tế, bạn sẽ load các template từ file JSON/YAML
        return {
            "greeting": [
                "Xin chào! Mình có thể giúp gì cho bạn?",
                "Chào bạn! Rất vui được gặp bạn. Mình có thể hỗ trợ gì không?",
                "Xin chào, mình là trợ lý ảo Zalo. Mình có thể giúp gì cho bạn hôm nay?"
            ],
            "farewell": [
                "Tạm biệt bạn! Hẹn gặp lại.",
                "Chào tạm biệt. Rất vui được hỗ trợ bạn.",
                "Tạm biệt và chúc bạn một ngày tốt lành nhé!"
            ],
            "thank": [
                "Không có gì, mình rất vui khi được giúp bạn!",
                "Rất vui khi được hỗ trợ bạn!",
                "Đó là nhiệm vụ của mình, cảm ơn bạn đã sử dụng dịch vụ!"
            ],
            "query_information": [
                "Theo thông tin mình có, {entity_value} {information}.",
                "Mình có thể cho bạn biết về {entity_value}: {information}.",
                "Thông tin về {entity_value} mà bạn cần là: {information}."
            ],
            "get_weather": [
                "Thời tiết ở {location} hiện tại là {weather_desc}, nhiệt độ khoảng {temp}°C.",
                "Dự báo thời tiết ở {location}: {weather_desc}, nhiệt độ từ {temp_min}°C đến {temp_max}°C.",
                "Hôm nay ở {location} trời {weather_desc}, nhiệt độ khoảng {temp}°C."
            ],
            "get_directions": [
                "Để đi từ vị trí của bạn đến {destination}, bạn có thể {direction}.",
                "Lộ trình từ vị trí hiện tại đến {destination}: {direction}.",
                "Để đến {destination}, bạn nên {direction}."
            ],
            "booking": [
                "Mình đã đặt {service_type} cho bạn vào {datetime}. Bạn có cần thêm thông tin gì không?",
                "Đã đặt {service_type} thành công! Thời gian: {datetime}. Thông tin đã được gửi đến bạn.",
                "Việc đặt {service_type} của bạn đã được xác nhận cho {datetime}."
            ],
            "complaint": [
                "Mình rất tiếc về trải nghiệm không tốt của bạn. Mình đã ghi nhận phản hồi và sẽ cải thiện.",
                "Xin lỗi bạn vì sự bất tiện này. Mình sẽ chuyển phản hồi của bạn đến bộ phận liên quan.",
                "Mình thành thật xin lỗi về vấn đề bạn gặp phải. Mình sẽ cố gắng hỗ trợ bạn giải quyết nhanh nhất."
            ],
            "help": [
                "Mình có thể giúp bạn với các thông tin về thời tiết, chỉ đường, đặt lịch và nhiều thứ khác. Bạn cần hỗ trợ gì?",
                "Mình là trợ lý ảo, có thể giúp bạn trả lời câu hỏi, tìm kiếm thông tin hoặc kết nối với dịch vụ. Bạn cần gì?",
                "Bạn có thể hỏi mình về thời tiết, địa điểm, đặt dịch vụ hoặc các thông tin khác. Mình sẽ cố gắng hỗ trợ bạn."
            ],
            "general_inquiry": [
                "Mình hiểu bạn đang tìm kiếm thông tin. Bạn có thể nêu rõ hơn về điều bạn cần không?",
                "Mình chưa chắc chắn mình hiểu đúng ý bạn. Bạn có thể chia sẻ thêm chi tiết không?",
                "Mình muốn giúp bạn tốt nhất có thể. Bạn có thể mô tả cụ thể hơn về điều bạn cần không?"
            ]
        }
        
    def generate(self, context_info: Dict[str, Any], message: str, conversation_history: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Tạo phản hồi dựa trên thông tin ngữ cảnh và tin nhắn
        
        Args:
            context_info: Thông tin ngữ cảnh từ ContextAnalyzer
            message: Nội dung tin nhắn cần phản hồi
            conversation_history: Lịch sử hội thoại (optional)
            
        Returns:
            Dict chứa phản hồi và thông tin bổ sung
        """
        intent = context_info.get("intent", {}).get("name", "general_inquiry")
        entities = context_info.get("entities", [])
        sentiment = context_info.get("sentiment", {}).get("overall", "neutral")
        
        # Chọn mẫu phản hồi dựa trên intent
        templates = self.response_templates.get(intent, self.response_templates["general_inquiry"])
        response_template = random.choice(templates)
        
        # Tạo phản hồi bằng cách điền thông tin vào template
        response_text = self._fill_template(response_template, intent, entities, message)
        
        # Tùy chỉnh giọng điệu dựa trên sentiment của người dùng
        response_text = self._adjust_tone(response_text, sentiment)
        
        # Tính confidence dựa trên intent và số lượng entities
        if intent in ["greeting", "farewell", "thank"]:
            confidence = 0.95  # Các intent đơn giản có confidence cao
        else:
            # Intent phức tạp: confidence dựa trên số entities đã điền vào template
            entity_count = len(entities)
            base_confidence = 0.7
            entity_bonus = min(0.2, entity_count * 0.05)  # Tối đa bonus 0.2
            confidence = base_confidence + entity_bonus
            
        # Tạo các phản hồi thay thế
        alternatives = self._generate_alternatives(intent, entities, sentiment)
            
        # Kết quả trả về
        result = {
            "response": response_text,
            "confidence": confidence,
            "alternatives": alternatives,
            "metadata": {
                "intent_matched": intent,
                "entities_used": [e["type"] for e in entities],
                "temperature": 0.7,
                "model_version": "template-based-1.0"
            }
        }
        
        return result
    
    def _fill_template(self, template: str, intent: str, entities: List[Dict[str, Any]], message: str) -> str:
        """
        Điền thông tin vào template
        
        Args:
            template: Template phản hồi
            intent: Intent được phát hiện
            entities: Các entities được phát hiện
            message: Tin nhắn gốc
            
        Returns:
            Phản hồi đã điền thông tin
        """
        response = template
        
        # Xử lý trường hợp đặc biệt trước
        if intent == "get_weather":
            # Lấy location từ entities
            location = "địa điểm của bạn"
            for entity in entities:
                if entity["type"] == "LOCATION":
                    location = entity["value"]
                    break
                    
            # Tạo thông tin thời tiết giả định
            weather_types = ["nắng", "mây", "mưa nhẹ", "nhiều mây", "âm u", "nắng nhẹ"]
            weather_desc = random.choice(weather_types)
            temp = random.randint(22, 35)
            temp_min = temp - random.randint(1, 4)
            temp_max = temp + random.randint(1, 4)
            
            # Điền vào template
            response = response.replace("{location}", location)
            response = response.replace("{weather_desc}", weather_desc)
            response = response.replace("{temp}", str(temp))
            response = response.replace("{temp_min}", str(temp_min))
            response = response.replace("{temp_max}", str(temp_max))
            
        elif intent == "get_directions":
            # Lấy destination từ entities
            destination = "điểm đến"
            for entity in entities:
                if entity["type"] == "LOCATION":
                    destination = entity["value"]
                    break
                    
            # Tạo hướng dẫn ngẫu nhiên
            directions = [
                "đi thẳng 500m, rẽ phải và tiếp tục đi thêm 200m",
                "đi theo hướng đông nam khoảng 1km",
                "sử dụng xe buýt số 8 hoặc số 54",
                "đi bộ khoảng 15 phút theo đường chính",
                "sử dụng dịch vụ gọi xe hoặc đi taxi"
            ]
            direction = random.choice(directions)
            
            # Điền vào template
            response = response.replace("{destination}", destination)
            response = response.replace("{direction}", direction)
            
        elif intent == "booking":
            # Lấy service type và datetime từ entities nếu có
            service_type = "dịch vụ"
            datetime = "thời gian đã chọn"
            
            for entity in entities:
                if entity["type"] == "SERVICE":
                    service_type = entity["value"]
                if entity["type"] == "DATETIME":
                    datetime = entity["value"]
                    
            # Điền vào template
            response = response.replace("{service_type}", service_type)
            response = response.replace("{datetime}", datetime)
            
        elif intent == "query_information":
            # Lấy giá trị entity
            entity_value = "thông tin bạn yêu cầu"
            entity_type = ""
            
            if entities:
                entity = entities[0]
                entity_value = entity["value"]
                entity_type = entity["type"]
                
            # Tạo thông tin giả định dựa trên loại entity
            information_templates = {
                "LOCATION": [
                    "là một địa điểm nổi tiếng với nhiều cảnh đẹp",
                    "có khí hậu ôn hòa và phong cảnh đẹp",
                    "là một địa điểm du lịch và làm việc phổ biến"
                ],
                "ORGANIZATION": [
                    "là tổ chức hoạt động trong lĩnh vực dịch vụ và thương mại",
                    "được thành lập vào năm 2010 và hiện có nhiều chi nhánh",
                    "là một trong những tổ chức hàng đầu trong lĩnh vực của họ"
                ],
                "SERVICE": [
                    "cung cấp nhiều tiện ích và dịch vụ chất lượng cao",
                    "là một lựa chọn phổ biến với giá cả hợp lý",
                    "nổi tiếng với chất lượng dịch vụ và sự tiện lợi"
                ],
                "PERSON": [
                    "là một người rất nổi tiếng trong lĩnh vực của họ",
                    "được nhiều người biết đến qua các hoạt động xã hội",
                    "có nhiều đóng góp quan trọng trong lĩnh vực chuyên môn"
                ],
                "DATETIME": [
                    "là thời điểm diễn ra nhiều sự kiện quan trọng",
                    "thường có thời tiết thuận lợi cho các hoạt động ngoài trời",
                    "là khoảng thời gian phù hợp cho việc bạn đang lên kế hoạch"
                ]
            }
            
            # Chọn thông tin phù hợp
            if entity_type in information_templates:
                information = random.choice(information_templates[entity_type])
            else:
                information = random.choice([
                    "là điều bạn đang quan tâm và mình có thể cung cấp thêm chi tiết nếu bạn cần",
                    "có nhiều thông tin liên quan mà mình có thể chia sẻ nếu bạn muốn",
                    "là chủ đề khá thú vị, bạn có muốn biết thêm chi tiết không"
                ])
                
            # Điền vào template
            response = response.replace("{entity_value}", entity_value)
            response = response.replace("{information}", information)
            
        # Xử lý các trường hợp còn lại
        # Trong template-based, không cần xử lý thêm vì các template đã đủ
        
        return response
        
    def _adjust_tone(self, response: str, sentiment: str) -> str:
        """
        Điều chỉnh giọng điệu phản hồi dựa trên sentiment của người dùng
        
        Args:
            response: Phản hồi gốc
            sentiment: Cảm xúc của người dùng
            
        Returns:
            Phản hồi đã điều chỉnh giọng điệu
        """
        if sentiment == "positive":
            # Với người dùng tích cực, thêm các từ thân thiện
            if random.random() < 0.5:
                friendly_additions = [
                    " Thật vui khi được giúp bạn!",
                    " Hy vọng bạn sẽ hài lòng!",
                    " Rất vui được hỗ trợ bạn!"
                ]
                response += random.choice(friendly_additions)
                
        elif sentiment == "negative":
            # Với người dùng tiêu cực, thêm lời xin lỗi hoặc lời hứa
            if not any(phrase in response for phrase in ["xin lỗi", "tiếc"]):
                apologetic_prefix = [
                    "Mình thành thật xin lỗi. ",
                    "Mình rất tiếc về điều đó. ",
                    "Mình hiểu cảm giác của bạn. "
                ]
                response = random.choice(apologetic_prefix) + response
                
        # Thêm các từ lịch sự nếu chưa có
        if random.random() < 0.3 and not any(phrase in response for phrase in self.polite_phrases):
            if not response.startswith("Dạ") and not response.startswith("Vâng"):
                response = "Dạ, " + response[0].lower() + response[1:]
                
        return response
        
    def _generate_alternatives(self, intent: str, entities: List[Dict[str, Any]], sentiment: str) -> List[Dict[str, Any]]:
        """
        Tạo các phản hồi thay thế
        
        Args:
            intent: Intent được phát hiện
            entities: Các entities được phát hiện
            sentiment: Cảm xúc của người dùng
            
        Returns:
            List các phản hồi thay thế
        """
        # Lấy các template khác cho intent
        templates = self.response_templates.get(intent, self.response_templates["general_inquiry"])
        
        alternatives = []
        # Lấy tối đa 2 phương án thay thế
        for _ in range(min(2, len(templates) - 1)):
            alt_template = random.choice(templates)
            # Đảm bảo không trùng template
            while alt_template in [alt["text"] for alt in alternatives]:
                alt_template = random.choice(templates)
                
            alt_response = self._fill_template(alt_template, intent, entities, "")
            alt_confidence = round(random.uniform(0.65, 0.85), 2)
            
            alternatives.append({
                "text": alt_response,
                "confidence": alt_confidence
            })
            
        return alternatives

# Sử dụng mô hình
if __name__ == "__main__":
    model = ResponseGeneratorModel(model_path="models/")
    
    # Giả lập dữ liệu ngữ cảnh
    context_samples = [
        {
            "intent": {"name": "greeting", "confidence": 0.95},
            "entities": [],
            "sentiment": {"overall": "neutral"}
        },
        {
            "intent": {"name": "get_weather", "confidence": 0.87},
            "entities": [{"type": "LOCATION", "value": "Hà Nội", "confidence": 0.92}],
            "sentiment": {"overall": "positive"}
        },
        {
            "intent": {"name": "booking", "confidence": 0.83},
            "entities": [
                {"type": "SERVICE", "value": "nhà hàng", "confidence": 0.91},
                {"type": "DATETIME", "value": "7 giờ tối mai", "confidence": 0.85}
            ],
            "sentiment": {"overall": "neutral"}
        },
        {
            "intent": {"name": "complaint", "confidence": 0.78},
            "entities": [],
            "sentiment": {"overall": "negative"}
        }
    ]
    
    # Thử nghiệm với các ngữ cảnh khác nhau
    for i, context in enumerate(context_samples):
        messages = [
            "Xin chào, bạn khỏe không?",
            "Thời tiết ở Hà Nội hôm nay thế nào?",
            "Mình muốn đặt bàn tại nhà hàng vào 7 giờ tối mai",
            "Dịch vụ của các bạn thật tệ, tôi không hài lòng"
        ]
        
        result = model.generate(context, messages[i])
        print(f"\nContext: {json.dumps(context, ensure_ascii=False)}")
        print(f"Message: {messages[i]}")
        print(f"Response: {result['response']}")
        print(f"Confidence: {result['confidence']:.2f}")
        if result["alternatives"]:
            print(f"Alternatives: {json.dumps(result['alternatives'], ensure_ascii=False)}") 