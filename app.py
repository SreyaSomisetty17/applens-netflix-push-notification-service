"""
Push notifications to mobile devices
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import httpx
import json
from kafka import KafkaProducer, KafkaConsumer
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Push Notification Service", version="1.0.0")

# Kafka setup
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)



# Service URLs
DEVICE_MANAGEMENT_SERVICE_URL = os.getenv("DEVICE_MANAGEMENT_SERVICE_URL", "http://localhost:9023")

# In-memory data store (for demo purposes)
data_db = {}


@app.get("/")
def health_check():
    return {"service": "applens-netflix-push-notification-service", "status": "healthy", "port": 9022}


@app.get("/health")
def detailed_health():
    return {
        "service": "applens-netflix-push-notification-service",
        "status": "healthy",
        "port": 9022,
        "version": "1.0.0"
    }



# No Kafka consumers configured



@app.get("/api/user/{user_id}")
def call_user(user_id: str = "default"):
    """Call applens-netflix-device-management-service service"""
    try:
        with httpx.Client() as client:
            response = client.get(f"{DEVICE_MANAGEMENT_SERVICE_URL}/devices/user/{user_id}")
            response.raise_for_status()
            return response.json()
    except httpx.RequestError as e:
        logger.error(f"Error calling applens-netflix-device-management-service: {e}")
        raise HTTPException(status_code=503, detail="applens-netflix-device-management-service unavailable")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9022)
