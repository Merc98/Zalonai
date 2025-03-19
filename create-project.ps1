# Script PowerShell tạo cấu trúc thư mục cho dự án Zalo AI Assistant
# Tạo bởi AI, dựa trên yêu cầu người dùng

# Lấy đường dẫn hiện tại
$baseDir = Get-Location

Write-Host "Bắt đầu tạo cấu trúc thư mục dự án tại: $baseDir" -ForegroundColor Green

# Danh sách thư mục cần tạo
$directories = @(
    # GitHub Workflows
    ".github\workflows",
    
    # Docs
    "docs\architecture",
    "docs\api",
    "docs\development",
    "docs\deployment",
    
    # Infrastructure
    "infra\kubernetes\base",
    "infra\kubernetes\overlays\dev",
    "infra\kubernetes\overlays\staging",
    "infra\kubernetes\overlays\prod",
    "infra\terraform\modules",
    "infra\terraform\environments",
    "infra\terraform\variables",
    "infra\docker\backend",
    "infra\docker\ai-services",
    "infra\docker\monitoring",
    
    # Backend
    "backend\cmd\api-gateway",
    "backend\cmd\auth-service",
    "backend\cmd\message-orchestrator",
    "backend\cmd\user-service",
    "backend\cmd\storage-service",
    "backend\cmd\rules-engine",
    "backend\internal\middleware",
    "backend\internal\database",
    "backend\internal\logger",
    "backend\internal\models",
    "backend\internal\kafka",
    "backend\internal\redis",
    "backend\pkg\common",
    "backend\pkg\types",
    "backend\pkg\utils",
    "backend\pkg\config",
    "backend\tests\integration",
    "backend\tests\e2e",
    
    # AI Services
    "ai-services\context-analyzer\app",
    "ai-services\context-analyzer\models",
    "ai-services\response-generator\app",
    "ai-services\response-generator\models",
    "ai-services\summary-creator\app",
    "ai-services\summary-creator\models",
    "ai-services\learning-engine\app",
    "ai-services\learning-engine\models",
    "ai-services\shared\preprocessing",
    "ai-services\shared\vectorization",
    "ai-services\shared\model_utils",
    
    # Clients
    "clients\android\app\src\main\java\com\zaloai\assistant\activities",
    "clients\android\app\src\main\java\com\zaloai\assistant\services",
    "clients\android\app\src\main\java\com\zaloai\assistant\adapters",
    "clients\android\app\src\main\java\com\zaloai\assistant\utils",
    "clients\android\app\src\main\res",
    "clients\android\app\src\test",
    "clients\android\gradle",
    "clients\ios\ZaloAIAssistant\Sources",
    "clients\ios\ZaloAIAssistant\Resources",
    "clients\ios\ZaloAIAssistant\Tests",
    "clients\ios\ZaloAIExtension",
    "clients\ios\ZaloAIAssistant.xcodeproj",
    "clients\desktop\src\main",
    "clients\desktop\src\renderer",
    "clients\desktop\src\common",
    "clients\desktop\assets",
    "clients\web\src\components",
    "clients\web\src\pages",
    "clients\web\src\services",
    "clients\web\src\hooks",
    "clients\web\src\store",
    "clients\web\src\utils",
    "clients\web\public",
    
    # Connectors
    "connectors\zalo-connector\src",
    "connectors\zalo-connector\tests",
    "connectors\messenger-connector\src",
    "connectors\messenger-connector\tests",
    "connectors\telegram-connector\src",
    "connectors\telegram-connector\tests",
    
    # Management
    "management\admin-dashboard\src",
    "management\admin-dashboard\public",
    "management\analytics-dashboard\src",
    "management\analytics-dashboard\public",
    "management\monitoring\grafana",
    "management\monitoring\prometheus",
    "management\monitoring\alertmanager",
    
    # Scripts
    "scripts\setup",
    "scripts\migration",
    "scripts\deployment",
    "scripts\testing"
)

# Tạo thư mục
foreach ($dir in $directories) {
    $fullPath = Join-Path -Path $baseDir -ChildPath $dir
    
    # Kiểm tra xem thư mục đã tồn tại chưa
    if (-not (Test-Path -Path $fullPath)) {
        try {
            New-Item -Path $fullPath -ItemType Directory -Force | Out-Null
            Write-Host "Đã tạo thư mục: $dir" -ForegroundColor Cyan
        }
        catch {
            Write-Host "Lỗi khi tạo thư mục $dir : $_" -ForegroundColor Red
        }
    }
    else {
        Write-Host "Thư mục đã tồn tại: $dir" -ForegroundColor Yellow
    }
}

# Tạo các tệp tin cơ bản
$files = @{
    ".github\workflows\backend-ci.yml" = "# CI Workflow cho backend"
    ".github\workflows\mobile-ci.yml" = "# CI Workflow cho mobile"
    ".github\workflows\frontend-ci.yml" = "# CI Workflow cho frontend"
    ".github\workflows\deploy.yml" = "# Workflow triển khai"
    "ai-services\context-analyzer\Dockerfile" = @"
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "app/main.py"]
"@
    "ai-services\response-generator\Dockerfile" = @"
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "app/main.py"]
"@
    "ai-services\summary-creator\Dockerfile" = @"
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "app/main.py"]
"@
    "ai-services\learning-engine\Dockerfile" = @"
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "app/main.py"]
"@
    "connectors\zalo-connector\Dockerfile" = @"
FROM golang:1.18-alpine

WORKDIR /app

COPY go.mod .
COPY go.sum .
RUN go mod download

COPY . .
RUN go build -o main ./src

CMD ["./main"]
"@
    "connectors\messenger-connector\Dockerfile" = @"
FROM golang:1.18-alpine

WORKDIR /app

COPY go.mod .
COPY go.sum .
RUN go mod download

COPY . .
RUN go build -o main ./src

CMD ["./main"]
"@
    "connectors\telegram-connector\Dockerfile" = @"
FROM golang:1.18-alpine

WORKDIR /app

COPY go.mod .
COPY go.sum .
RUN go mod download

COPY . .
RUN go build -o main ./src

CMD ["./main"]
"@
    "clients\android\app\build.gradle" = "// Android app build configuration"
    "clients\android\settings.gradle" = "// Android project settings"
    "clients\desktop\package.json" = @"
{
  "name": "zalo-ai-assistant-desktop",
  "version": "0.1.0",
  "description": "Zalo AI Assistant Desktop Client",
  "main": "src/main/index.js",
  "scripts": {
    "start": "electron ."
  },
  "dependencies": {
    "electron": "^13.0.0"
  }
}
"@
    "clients\desktop\electron-builder.yml" = @"
appId: com.zaloai.assistant
productName: Zalo AI Assistant
copyright: Copyright © 2023
"@
    "clients\web\package.json" = @"
{
  "name": "zalo-ai-assistant-web",
  "version": "0.1.0",
  "private": true,
  "dependencies": {
    "react": "^17.0.2",
    "react-dom": "^17.0.2"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build"
  }
}
"@
    "clients\web\tsconfig.json" = @"
{
  "compilerOptions": {
    "target": "es5",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "esModuleInterop": true,
    "allowSyntheticDefaultImports": true,
    "strict": true,
    "forceConsistentCasingInFileNames": true,
    "noFallthroughCasesInSwitch": true,
    "module": "esnext",
    "moduleResolution": "node",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx"
  },
  "include": ["src"]
}
"@
    "management\admin-dashboard\package.json" = @"
{
  "name": "admin-dashboard",
  "version": "0.1.0",
  "dependencies": {
    "react": "^17.0.2",
    "react-dom": "^17.0.2"
  }
}
"@
    "management\analytics-dashboard\package.json" = @"
{
  "name": "analytics-dashboard",
  "version": "0.1.0",
  "dependencies": {
    "react": "^17.0.2",
    "react-dom": "^17.0.2",
    "recharts": "^2.1.9"
  }
}
"@
    ".gitignore" = @"
# Binaries
*.exe
*.dll
*.so
*.dylib

# Output directories
bin/
dist/
build/

# Dependency directories
node_modules/
vendor/

# Environment variables
.env
.env.local

# IDE settings
.idea/
.vscode/

# Logs
*.log

# OS specific files
.DS_Store
Thumbs.db
"@
    "README.md" = @"
# Zalo AI Assistant

Trợ lý AI thông minh tích hợp với nền tảng Zalo.

## Tính năng

- Phân tích ngữ cảnh tin nhắn
- Tạo phản hồi thông minh
- Tóm tắt cuộc hội thoại
- Học phong cách trò chuyện của người dùng

## Cấu trúc dự án

Dự án được tổ chức thành các thành phần sau:

- Backend services (Golang)
- AI services (Python)
- Multi-platform clients (Android, iOS, Desktop, Web)
- Integration connectors
- Management dashboards

## Hướng dẫn cài đặt

### Yêu cầu

- Docker và Docker Compose
- Kubernetes (cho môi trường production)
- Go 1.18+
- Python 3.9+
- Node.js 14+

### Thiết lập môi trường phát triển

```bash
# Clone repository
git clone https://github.com/your-org/zalo-ai-assistant.git
cd zalo-ai-assistant

# Chạy môi trường phát triển local
docker-compose up -d
```
"@
    "CONTRIBUTING.md" = @"
# Hướng dẫn đóng góp

Cảm ơn bạn đã quan tâm đến việc đóng góp cho dự án Zalo AI Assistant!

## Quy trình đóng góp

1. Fork repository
2. Tạo nhánh feature mới (`git checkout -b feature/amazing-feature`)
3. Commit thay đổi của bạn (`git commit -m 'Add some amazing feature'`)
4. Push lên nhánh của bạn (`git push origin feature/amazing-feature`)
5. Mở Pull Request

## Coding standards

- Tuân thủ style guide tương ứng với từng ngôn ngữ lập trình
- Viết tests cho các tính năng mới
- Đảm bảo tất cả tests đều pass
- Cập nhật tài liệu nếu cần thiết
"@
    "LICENSE" = @"
MIT License

Copyright (c) 2023 Zalo AI Assistant

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"@
    "docker-compose.yml" = @"
version: '3.8'

services:
  # Backend Services
  api-gateway:
    build: ./backend/cmd/api-gateway
    ports:
      - "8080:8080"
    depends_on:
      - auth-service
      - message-orchestrator
      - user-service
    environment:
      - ENV=development

  auth-service:
    build: ./backend/cmd/auth-service
    environment:
      - ENV=development
      - DB_HOST=postgres

  message-orchestrator:
    build: ./backend/cmd/message-orchestrator
    depends_on:
      - kafka
      - context-analyzer
      - response-generator
    environment:
      - ENV=development
      - KAFKA_BROKERS=kafka:9092

  user-service:
    build: ./backend/cmd/user-service
    depends_on:
      - postgres
    environment:
      - ENV=development
      - DB_HOST=postgres

  # AI Services
  context-analyzer:
    build: ./ai-services/context-analyzer
    environment:
      - MODEL_PATH=/models
      - LOG_LEVEL=debug
    volumes:
      - ./ai-services/context-analyzer/models:/models

  response-generator:
    build: ./ai-services/response-generator
    environment:
      - MODEL_PATH=/models
      - LOG_LEVEL=debug
    volumes:
      - ./ai-services/response-generator/models:/models

  # Databases
  postgres:
    image: postgres:13
    environment:
      - POSTGRES_USER=zaloai
      - POSTGRES_PASSWORD=zaloai
      - POSTGRES_DB=zaloai
    volumes:
      - postgres-data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:6
    ports:
      - "6379:6379"
    volumes:
      - redis-data:/data

  # Messaging
  kafka:
    image: confluentinc/cp-kafka:6.2.0
    depends_on:
      - zookeeper
    ports:
      - "9092:9092"
    environment:
      - KAFKA_BROKER_ID=1
      - KAFKA_ZOOKEEPER_CONNECT=zookeeper:2181
      - KAFKA_ADVERTISED_LISTENERS=PLAINTEXT://kafka:9092
      - KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=1

  zookeeper:
    image: confluentinc/cp-zookeeper:6.2.0
    ports:
      - "2181:2181"
    environment:
      - ZOOKEEPER_CLIENT_PORT=2181

  # Monitoring
  prometheus:
    image: prom/prometheus:v2.30.0
    ports:
      - "9090:9090"
    volumes:
      - ./management/monitoring/prometheus:/etc/prometheus
      - prometheus-data:/prometheus

  grafana:
    image: grafana/grafana:8.1.0
    ports:
      - "3000:3000"
    volumes:
      - ./management/monitoring/grafana:/etc/grafana/provisioning
      - grafana-data:/var/lib/grafana

volumes:
  postgres-data:
  redis-data:
  prometheus-data:
  grafana-data:
"@
}

foreach ($file in $files.Keys) {
    $fullPath = Join-Path -Path $baseDir -ChildPath $file
    $content = $files[$file]
    
    # Kiểm tra xem tệp tin đã tồn tại chưa
    if (-not (Test-Path -Path $fullPath)) {
        try {
            New-Item -Path $fullPath -ItemType File -Force | Out-Null
            Set-Content -Path $fullPath -Value $content -Encoding UTF8
            Write-Host "Đã tạo tệp tin: $file" -ForegroundColor Green
        }
        catch {
            Write-Host "Lỗi khi tạo tệp tin $file : $_" -ForegroundColor Red
        }
    }
    else {
        Write-Host "Tệp tin đã tồn tại: $file" -ForegroundColor Yellow
    }
}

Write-Host "`nQuá trình tạo cấu trúc thư mục dự án đã hoàn tất!" -ForegroundColor Magenta
Write-Host "Tổng số thư mục đã tạo: $($directories.Count)" -ForegroundColor Magenta
Write-Host "Tổng số tệp tin đã tạo: $($files.Count)" -ForegroundColor Magenta
Write-Host "`nBạn có thể xem cấu trúc dự án bằng lệnh: Get-ChildItem -Recurse | Where-Object { !$_.PSIsContainer } | Measure-Object | Select-Object Count" -ForegroundColor Cyan 