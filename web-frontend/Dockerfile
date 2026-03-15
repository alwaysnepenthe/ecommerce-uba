FROM python:3.9-slim

WORKDIR /app

# 安装系统依赖（cryptography 编译需要）
RUN apt-get update && apt-get install -y gcc python3-dev

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


COPY app.py .
COPY templates/ templates/

CMD ["python", "app.py"]