# Script PowerShell tao cau truc thu muc cho du an Zalo AI Assistant
$baseDir = Get-Location
Write-Host "Bat dau tao cau truc thu muc du an tai: $baseDir" -ForegroundColor Green

# Tao thu muc
function New-ProjectDirectory {
    param (
        [string]$Path
    )
    
    $fullPath = Join-Path -Path $baseDir -ChildPath $Path
    
    if (-not (Test-Path -Path $fullPath)) {
        try {
            New-Item -Path $fullPath -ItemType Directory -Force | Out-Null
            Write-Host "Da tao thu muc: $Path" -ForegroundColor Cyan
        }
        catch {
            Write-Host "Loi khi tao thu muc $Path : $_" -ForegroundColor Red
        }
    }
    else {
        Write-Host "Thu muc da ton tai: $Path" -ForegroundColor Yellow
    }
}

# Danh sach thu muc can tao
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

# Tao tat ca thu muc
foreach ($dir in $directories) {
    New-ProjectDirectory -Path $dir
}

# Tao file chuong trinh
function New-ProjectFile {
    param (
        [string]$Path,
        [string]$Content
    )
    
    $fullPath = Join-Path -Path $baseDir -ChildPath $Path
    
    if (-not (Test-Path -Path $fullPath)) {
        try {
            New-Item -Path $fullPath -ItemType File -Force | Out-Null
            Set-Content -Path $fullPath -Value $Content -Encoding UTF8
            Write-Host "Da tao tep tin: $Path" -ForegroundColor Green
        }
        catch {
            Write-Host "Loi khi tao tep tin $Path : $_" -ForegroundColor Red
        }
    }
    else {
        Write-Host "Tep tin da ton tai: $Path" -ForegroundColor Yellow
    }
}

# Tao file README.md
$readmeContent = @"
# Zalo AI Assistant

Tro ly AI thong minh tich hop voi nen tang Zalo.

## Tinh nang

- Phan tich ngu canh tin nhan
- Tao phan hoi thong minh
- Tom tat cuoc hoi thoai
- Hoc phong cach tro chuyen cua nguoi dung

## Cau truc du an

Du an duoc to chuc thanh cac thanh phan sau:

- Backend services (Golang)
- AI services (Python)
- Multi-platform clients (Android, iOS, Desktop, Web)
- Integration connectors
- Management dashboards

## Huong dan cai dat

### Yeu cau

- Docker va Docker Compose
- Kubernetes (cho moi truong production)
- Go 1.18+
- Python 3.9+
- Node.js 14+

### Thiet lap moi truong phat trien

```bash
# Clone repository
git clone https://github.com/your-org/zalo-ai-assistant.git
cd zalo-ai-assistant

# Chay moi truong phat trien local
docker-compose up -d
```
"@

New-ProjectFile -Path "README.md" -Content $readmeContent

# Tao file .gitignore
$gitignoreContent = @"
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

New-ProjectFile -Path ".gitignore" -Content $gitignoreContent

# Tao file docker-compose.yml
$dockerComposeContent = @"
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

New-ProjectFile -Path "docker-compose.yml" -Content $dockerComposeContent

# Tao workflow files
New-ProjectFile -Path ".github\workflows\backend-ci.yml" -Content "# CI Workflow cho backend"
New-ProjectFile -Path ".github\workflows\mobile-ci.yml" -Content "# CI Workflow cho mobile"
New-ProjectFile -Path ".github\workflows\frontend-ci.yml" -Content "# CI Workflow cho frontend"
New-ProjectFile -Path ".github\workflows\deploy.yml" -Content "# Workflow trien khai"

# Tao Dockerfile cho AI Services
$aiDockerfileContent = @"
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "app/main.py"]
"@

New-ProjectFile -Path "ai-services\context-analyzer\Dockerfile" -Content $aiDockerfileContent
New-ProjectFile -Path "ai-services\response-generator\Dockerfile" -Content $aiDockerfileContent
New-ProjectFile -Path "ai-services\summary-creator\Dockerfile" -Content $aiDockerfileContent
New-ProjectFile -Path "ai-services\learning-engine\Dockerfile" -Content $aiDockerfileContent

# Tao Dockerfile cho Connectors
$connectorDockerfileContent = @"
FROM golang:1.18-alpine

WORKDIR /app

COPY go.mod .
COPY go.sum .
RUN go mod download

COPY . .
RUN go build -o main ./src

CMD ["./main"]
"@

New-ProjectFile -Path "connectors\zalo-connector\Dockerfile" -Content $connectorDockerfileContent
New-ProjectFile -Path "connectors\messenger-connector\Dockerfile" -Content $connectorDockerfileContent
New-ProjectFile -Path "connectors\telegram-connector\Dockerfile" -Content $connectorDockerfileContent

# Tao file cho Web client
$webPackageJsonContent = @"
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

New-ProjectFile -Path "clients\web\package.json" -Content $webPackageJsonContent

# Thong ke ket qua
Write-Host "`nQua trinh tao cau truc thu muc du an da hoan tat!" -ForegroundColor Magenta
Write-Host "Tong so thu muc da tao: $($directories.Count)" -ForegroundColor Magenta
Write-Host "`nBan co the xem cau truc du an bang lenh:" -ForegroundColor Cyan
Write-Host "Get-ChildItem -Recurse | Where-Object { !`$_.PSIsContainer } | Measure-Object | Select-Object Count" -ForegroundColor Cyan 