FROM python:3.12-slim

WORKDIR /app
COPY app/ /app/app/
COPY redteam/ /app/redteam/

EXPOSE 8080
CMD ["python3", "app/gateway.py"]
