from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from livekit import api
import logging

from app.database import get_db
from app.models import Room, Participant
from app.schemas import RoomCreate, RoomResponse, TokenRequest, TokenResponse
from app.services.loadbalancer import load_balancer
from app.services.replication import track_replicator
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/rooms", tags=["rooms"])


@router.post("/", response_model=RoomResponse)
async def create_room(room_data: RoomCreate, db: Session = Depends(get_db)):
    """
    Create a new room and assign it to a LiveKit pod.
    The host will connect to this pod.
    """
    # Check if room already exists
    existing_room = db.query(Room).filter(Room.room_name == room_data.room_name).first()
    if existing_room:
        raise HTTPException(status_code=400, detail="Room already exists")
    
    # Select optimal pod for host
    host_pod_url = load_balancer.get_optimal_host_pod()
    
    # All pods will serve viewers (horizontal scalability)
    viewer_pods = settings.livekit_pods.copy()
    
    # Create room in database
    room = Room(
        room_name=room_data.room_name,
        host_pod_url=host_pod_url,
        viewer_pods=viewer_pods,
        is_active=True
    )
    db.add(room)
    db.commit()
    db.refresh(room)
    
    logger.info(f"Room created: {room_data.room_name} on host pod: {host_pod_url}")
    logger.info(f"Viewer pods: {viewer_pods}")
    
    # Start track replication to viewer pods (asynchronously)
    # This will duplicate tracks from host pod to all viewer pods
    try:
        await track_replicator.start_track_replication(
            room_name=room_data.room_name,
            host_pod_url=host_pod_url,
            viewer_pods=viewer_pods
        )
    except Exception as e:
        logger.error(f"Error starting track replication: {e}")
    
    return room


@router.get("/{room_name}", response_model=RoomResponse)
def get_room(room_name: str, db: Session = Depends(get_db)):
    """Get room information"""
    room = db.query(Room).filter(Room.room_name == room_name).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@router.post("/token", response_model=TokenResponse)
async def generate_token(token_request: TokenRequest, db: Session = Depends(get_db)):
    """
    Generate a LiveKit access token for a participant.
    - Host connects to the host pod
    - Viewers are distributed across all available pods for horizontal scalability
    """
    # Get room from database
    room = db.query(Room).filter(Room.room_name == token_request.room_name).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    # Determine which pod to connect to
    if token_request.participant_type == "host":
        # Host connects to the designated host pod
        server_url_internal = room.host_pod_url
    else:
        # Viewer - use load balancer to distribute across pods
        server_url_internal = await load_balancer.get_optimal_viewer_pod(
            room_name=token_request.room_name,
            current_viewer_pods=room.viewer_pods
        )
    
    # Convert to external URL for browser connection
    server_url_external = load_balancer.to_external_url(server_url_internal)
    
    # Create participant record
    participant = Participant(
        room_name=token_request.room_name,
        participant_identity=token_request.participant_identity,
        participant_type=token_request.participant_type,
        pod_url=server_url_internal,
        is_connected=True
    )
    db.add(participant)
    db.commit()
    
    # Generate LiveKit access token
    token = api.AccessToken(settings.livekit_api_key, settings.livekit_api_secret)
    token.with_identity(token_request.participant_identity) \
         .with_name(token_request.participant_identity) \
         .with_grants(api.VideoGrants(
             room_join=True,
             room=token_request.room_name,
             can_publish=True,  # Allow all participants to publish
             can_subscribe=True,
             can_publish_data=True
         ))
    
    jwt_token = token.to_jwt()
    
    logger.info(f"Generated token for {token_request.participant_identity} "
                f"({token_request.participant_type}) in room {token_request.room_name} "
                f"connecting to {server_url_external}")
    
    return TokenResponse(
        token=jwt_token,
        server_url=server_url_external,
        room_name=token_request.room_name,
        participant_identity=token_request.participant_identity
    )


@router.delete("/{room_name}")
async def delete_room(room_name: str, db: Session = Depends(get_db)):
    """Delete a room and stop track replication"""
    room = db.query(Room).filter(Room.room_name == room_name).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    # Stop track replication
    await track_replicator.stop_track_replication(room_name)
    
    # Delete participants
    db.query(Participant).filter(Participant.room_name == room_name).delete()
    
    # Delete room
    db.delete(room)
    db.commit()
    
    logger.info(f"Room deleted: {room_name}")
    return {"message": "Room deleted successfully"}


@router.get("/{room_name}/replication-status")
def get_replication_status(room_name: str):
    """Get track replication status for a room"""
    status = track_replicator.get_replication_status(room_name)
    return status

