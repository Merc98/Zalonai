FROM golang:1.21-alpine AS builder

WORKDIR /app

# Copy go.mod và go.sum (sẽ tạo sau)
COPY go.mod go.sum ./
RUN go mod download

# Copy source code
COPY . .

# Build ứng dụng
RUN CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o api-gateway ./cmd/api-gateway

# Stage 2: Tạo image nhẹ hơn để chạy
FROM alpine:latest  

WORKDIR /root/

# Cài đặt các gói cần thiết
RUN apk --no-cache add ca-certificates tzdata

# Copy binary từ stage builder
COPY --from=builder /app/api-gateway .

# Expose port
EXPOSE 8080

# Chạy ứng dụng
CMD ["./api-gateway"] 