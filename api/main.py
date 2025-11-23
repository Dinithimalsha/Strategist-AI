from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from api.stream_manager import StreamManager
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Strategist.AI Pit Wall API", version="2.0.0")

# CORS Configuration for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize StreamManager
stream_manager = StreamManager()

@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "online",
        "service": "Strategist.AI Pit Wall",
        "version": "2.0.0"
    }

@app.get("/health")
async def health():
    """Detailed health check."""
    return {
        "status": "healthy",
        "connections": len(stream_manager.active_connections)
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time telemetry streaming.
    """
    await stream_manager.connect(websocket)
    
    try:
        # Keep connection alive and listen for client messages (optional)
        while True:
            # We could receive config changes from UI here
            data = await websocket.receive_text()
            logging.info(f"Received from client: {data}")
            
    except WebSocketDisconnect:
        stream_manager.disconnect(websocket)
        logging.info("Client disconnected")
    except Exception as e:
        logging.error(f"WebSocket error: {e}")
        stream_manager.disconnect(websocket)
