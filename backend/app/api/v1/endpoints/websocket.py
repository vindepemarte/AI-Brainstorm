from fastapi import WebSocket, WebSocketDisconnect, APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, List
import json
import asyncio
from datetime import datetime

from app.db.database import get_db
from app.services.collaboration_service import CollaborationService
from app.models.schemas import CollaborationRequest, WebSocketMessage
from app.services.conversation_service import ConversationService

router = APIRouter()


class ConnectionManager:
    """Manages WebSocket connections for real-time collaboration."""
    
    def __init__(self):
        self.active_connections: Dict[int, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, conversation_id: int):
        """Accept and store a new WebSocket connection."""
        await websocket.accept()
        if conversation_id not in self.active_connections:
            self.active_connections[conversation_id] = []
        self.active_connections[conversation_id].append(websocket)
    
    def disconnect(self, websocket: WebSocket, conversation_id: int):
        """Remove a WebSocket connection."""
        if conversation_id in self.active_connections:
            self.active_connections[conversation_id].remove(websocket)
            if not self.active_connections[conversation_id]:
                del self.active_connections[conversation_id]
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Send a message to a specific WebSocket connection."""
        try:
            await websocket.send_text(message)
        except:
            pass
    
    async def broadcast_to_conversation(self, message: dict, conversation_id: int):
        """Send a message to all connections for a conversation."""
        if conversation_id in self.active_connections:
            message_text = json.dumps(message)
            connections_to_remove = []
            
            for connection in self.active_connections[conversation_id]:
                try:
                    await connection.send_text(message_text)
                except:
                    connections_to_remove.append(connection)
            
            # Remove dead connections
            for connection in connections_to_remove:
                self.active_connections[conversation_id].remove(connection)


manager = ConnectionManager()


@router.websocket("/collaborate/{conversation_id}")
async def websocket_collaborate(
    websocket: WebSocket,
    conversation_id: int,
    db: Session = Depends(get_db)
):
    """WebSocket endpoint for real-time collaboration."""
    await manager.connect(websocket, conversation_id)
    
    try:
        # Verify conversation exists
        conversation = ConversationService.get_conversation(db=db, conversation_id=conversation_id)
        if not conversation:
            await websocket.send_text(json.dumps({
                "type": "error",
                "data": {"message": "Conversation not found"}
            }))
            await websocket.close()
            return
        
        # Send connection confirmation
        await manager.send_personal_message(
            json.dumps({
                "type": "connected",
                "data": {
                    "conversation_id": conversation_id,
                    "message": "Connected to collaboration session"
                }
            }),
            websocket
        )
        
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            if message_data.get("type") == "collaborate":
                await handle_collaboration_request(
                    websocket, conversation_id, message_data.get("data", {}), db
                )
            elif message_data.get("type") == "ping":
                await manager.send_personal_message(
                    json.dumps({"type": "pong", "data": {}}),
                    websocket
                )
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, conversation_id)
    except Exception as e:
        await manager.send_personal_message(
            json.dumps({
                "type": "error",
                "data": {"message": f"Error: {str(e)}"}
            }),
            websocket
        )
        manager.disconnect(websocket, conversation_id)


async def handle_collaboration_request(
    websocket: WebSocket,
    conversation_id: int,
    request_data: dict,
    db: Session
):
    """Handle collaboration request through WebSocket."""
    try:
        # Send status update
        await manager.broadcast_to_conversation(
            {
                "type": "status",
                "data": {
                    "message": "Starting collaboration...",
                    "timestamp": datetime.utcnow().isoformat()
                }
            },
            conversation_id
        )
        
        # Create collaboration request
        collaboration_request = CollaborationRequest(
            conversation_id=conversation_id,
            message=request_data.get("message", ""),
            team_id=request_data.get("team_id"),
            max_iterations=request_data.get("max_iterations", 3)
        )
        
        # Send agent execution updates
        await manager.broadcast_to_conversation(
            {
                "type": "agent_start",
                "data": {
                    "agent_role": "responder",
                    "message": "Generating initial response...",
                    "timestamp": datetime.utcnow().isoformat()
                }
            },
            conversation_id
        )
        
        # Execute collaboration (this could be enhanced to stream agent responses)
        result = await CollaborationService.execute_collaboration(
            db=db,
            request=collaboration_request
        )
        
        # Send iteration updates
        for i in range(result.iterations_performed):
            await manager.broadcast_to_conversation(
                {
                    "type": "iteration_complete",
                    "data": {
                        "iteration": i + 1,
                        "total_iterations": result.iterations_performed,
                        "timestamp": datetime.utcnow().isoformat()
                    }
                },
                conversation_id
            )
            await asyncio.sleep(0.1)  # Small delay for UX
        
        # Send final result
        await manager.broadcast_to_conversation(
            {
                "type": "collaboration_complete",
                "data": {
                    "message_id": result.message_id,
                    "final_response": result.final_response,
                    "iterations_performed": result.iterations_performed,
                    "total_tokens": result.total_tokens,
                    "total_cost": float(result.total_cost),
                    "trace_url": result.trace_url,
                    "timestamp": datetime.utcnow().isoformat()
                }
            },
            conversation_id
        )
        
    except Exception as e:
        await manager.broadcast_to_conversation(
            {
                "type": "error",
                "data": {
                    "message": f"Collaboration failed: {str(e)}",
                    "timestamp": datetime.utcnow().isoformat()
                }
            },
            conversation_id
        )


@router.get("/collaborate/{conversation_id}/status")
async def get_collaboration_status(conversation_id: int, db: Session = Depends(get_db)):
    """Get current collaboration status for a conversation."""
    # Check if there are active connections
    active_connections = len(manager.active_connections.get(conversation_id, []))
    
    return {
        "conversation_id": conversation_id,
        "active_connections": active_connections,
        "status": "active" if active_connections > 0 else "inactive"
    }