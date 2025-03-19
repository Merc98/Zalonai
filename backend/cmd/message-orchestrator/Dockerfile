FROM golang:1.21-alpine AS builder

WORKDIR /app

# Copy go.mod và go.sum
COPY go.mod go.sum ./
RUN go mod download

# Copy source code
COPY . .

# Build ứng dụng
RUN CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o message-orchestrator ./cmd/message-orchestrator

# Stage 2: Tạo image nhẹ hơn để chạy
FROM alpine:latest

WORKDIR /root/

# Cài đặt các gói cần thiết
RUN apk --no-cache add ca-certificates tzdata

# Copy binary từ stage builder
COPY --from=builder /app/message-orchestrator .

# Expose port
EXPOSE 8082

# Chạy ứng dụng
CMD ["./message-orchestrator"] 