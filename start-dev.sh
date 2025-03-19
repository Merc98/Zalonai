#!/bin/bash

# Hiển thị banner
echo "==============================================="
echo "   Khởi động Zalo AI Assistant - Dev Mode     "
echo "==============================================="

# Kiểm tra Docker đã được cài đặt
if ! command -v docker &> /dev/null; then
    echo "Error: Docker không được cài đặt. Vui lòng cài đặt Docker trước."
    exit 1
fi

# Kiểm tra Docker Compose đã được cài đặt
if ! command -v docker-compose &> /dev/null; then
    echo "Error: Docker Compose không được cài đặt. Vui lòng cài đặt Docker Compose trước."
    exit 1
fi

# Tạo các thư mục cần thiết nếu chưa tồn tại
mkdir -p ai-services/context-analyzer/models
mkdir -p ai-services/response-generator/models

echo "Khởi động các dịch vụ..."
docker-compose -f docker-compose.dev.yml up -d

# Kiểm tra trạng thái các container
echo ""
echo "Trạng thái các dịch vụ:"
docker-compose -f docker-compose.dev.yml ps

echo ""
echo "Ứng dụng đã được khởi động!"
echo "API Gateway: http://localhost:8080"
echo "Auth Service: http://localhost:8081"
echo "Message Orchestrator: http://localhost:8082"
echo "Context Analyzer: http://localhost:8000"
echo "Response Generator: http://localhost:8001"
echo "Zalo Connector: http://localhost:8090"
echo "PgAdmin: http://localhost:5050"
echo "Kafka UI: http://localhost:8090"
echo ""
echo "Sử dụng 'docker-compose -f docker-compose.dev.yml logs -f' để xem logs."
echo "Sử dụng 'docker-compose -f docker-compose.dev.yml down' để dừng tất cả dịch vụ." 