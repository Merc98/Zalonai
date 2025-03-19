# Zalo AI Assistant

Hệ thống trợ lý ảo thông minh cho nền tảng Zalo sử dụng các mô hình AI tiên tiến để cung cấp trải nghiệm tương tác tự nhiên và hữu ích cho người dùng.

## Kiến trúc hệ thống

Hệ thống được xây dựng với kiến trúc vi dịch vụ (microservices), bao gồm:

### Backend Services (Go)

- **API Gateway**: Điểm vào chính của hệ thống, xử lý xác thực và định tuyến yêu cầu
- **Auth Service**: Quản lý xác thực người dùng và phân quyền
- **Message Orchestrator**: Điều phối việc xử lý tin nhắn giữa các dịch vụ

### AI Services (Python)

- **Context Analyzer**: Phân tích ngữ cảnh cuộc trò chuyện, trích xuất thực thể và ý định
- **Response Generator**: Tạo phản hồi thông minh dựa trên phân tích ngữ cảnh

### Connectors

- **Zalo Connector**: Kết nối với nền tảng Zalo thông qua Zalo API

## Yêu cầu hệ thống

- Docker và Docker Compose
- Go 1.21+
- Python 3.9+
- PostgreSQL
- Redis
- Kafka

## Cài đặt và Chạy

### Môi trường phát triển

1. Clone repository:

```bash
git clone https://github.com/yourusername/zalo-ai-assistant.git
cd zalo-ai-assistant
```

2. Chạy script khởi động:

```bash
chmod +x start-dev.sh
./start-dev.sh
```

Script này sẽ:

- Kiểm tra các yêu cầu cần thiết
- Tạo các thư mục cần thiết
- Khởi động tất cả các dịch vụ với Docker Compose

### Truy cập các dịch vụ

- API Gateway: http://localhost:8080
- Auth Service: http://localhost:8081
- Message Orchestrator: http://localhost:8082
- Context Analyzer: http://localhost:8000
- Response Generator: http://localhost:8001
- Zalo Connector: http://localhost:8090
- PgAdmin: http://localhost:5050 (admin@zaloai.com / admin)
- Kafka UI: http://localhost:8090

## Thiết lập dữ liệu thực tế

Để hệ thống hoạt động được trong môi trường thực tế, bạn cần thiết lập một số dữ liệu sau:

### 1. Cơ sở dữ liệu

Dự án sử dụng PostgreSQL. Khởi tạo database bằng cách:

```bash
psql -h localhost -U zaloai -d postgres -f scripts/setup/init-db.sql
```

### 2. Biến môi trường

Sao chép file `.env.example` thành `.env` và cập nhật các thông tin cần thiết:

```bash
cp .env.example .env
# Sửa các thông tin liên quan đến kết nối database, jwt secret, zalo api...
```

### 3. Mô hình AI

Tải mô hình AI cho các dịch vụ:

- Context Analyzer:

  - Tạo thư mục `ai-services/context-analyzer/models`
  - Tải mô hình NLP phù hợp (VD: mô hình nhúng từ tiếng Việt)
  - Hoặc sử dụng mô hình mẫu trong `ai-services/context-analyzer/sample_model.py`

- Response Generator:
  - Tạo thư mục `ai-services/response-generator/models`
  - Tải mô hình NLG/template phù hợp
  - Hoặc sử dụng mô hình mẫu trong `ai-services/response-generator/sample_model.py`

### 4. Đăng ký Zalo API

Để kết nối với Zalo, bạn cần đăng ký và lấy thông tin API:

1. Đăng ký tài khoản tại [Zalo Developer](https://developers.zalo.me/)
2. Tạo Official Account và ứng dụng
3. Lấy App ID và Secret Key
4. Cập nhật thông tin này vào file `.env` và `connectors/zalo-connector/config.yaml`
5. Thiết lập webhook URL cho ứng dụng Zalo

### 5. Khởi động hệ thống

Sau khi hoàn tất các thiết lập, khởi động hệ thống bằng cách:

```bash
docker-compose -f docker-compose.dev.yml build auth-service
docker-compose -f docker-compose.dev.yml up -d
```

## Phát triển

### Backend Services (Go)

Các dịch vụ backend được phát triển bằng Go, sử dụng:

- Gin Web Framework
- GORM cho ORM
- JWT cho xác thực
- Kafka cho messaging

### AI Services (Python)

Các dịch vụ AI được phát triển bằng Python, sử dụng:

- FastAPI framework
- Transformers và PyTorch cho mô hình NLP
- Scikit-learn cho phân tích dữ liệu

## Đóng góp

Vui lòng đọc [CONTRIBUTING.md](CONTRIBUTING.md) để biết chi tiết về quy trình phát triển và gửi pull request.

## Giấy phép

Dự án này được cấp phép theo giấy phép MIT - xem file [LICENSE](LICENSE) để biết thêm chi tiết.
