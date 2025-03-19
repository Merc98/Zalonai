FROM python:3.9-slim

WORKDIR /app

# Cài đặt dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Tạo thư mục cho models
RUN mkdir -p /app/models

# Expose port
EXPOSE 8001

# Start command
CMD ["python", "main.py"]
