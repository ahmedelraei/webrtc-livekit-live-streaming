from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from app.database import get_db
from app.models import Room, Participant
from app.schemas import StatsResponse, PodStats
from app.services.loadbalancer import load_balancer

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("/", response_model=StatsResponse)
async def get_stats(db: Session = Depends(get_db)):
    """Get overall system statistics"""
    
    # Get total counts
    total_rooms = db.query(Room).filter(Room.is_active == True).count()
    total_participants = db.query(Participant).filter(Participant.is_connected == True).count()
    
    # Get per-pod statistics
    pod_stats = []
    for pod_url in load_balancer.pods:
        # Count rooms hosted on this pod
        room_count = db.query(Room).filter(
            Room.host_pod_url == pod_url,
            Room.is_active == True
        ).count()
        
        # Count participants connected to this pod
        participant_count = db.query(Participant).filter(
            Participant.pod_url == pod_url,
            Participant.is_connected == True
        ).count()
        
        pod_stats.append(PodStats(
            pod_url=load_balancer.to_external_url(pod_url),
            room_count=room_count,
            participant_count=participant_count,
            status="healthy"
        ))
    
    return StatsResponse(
        total_rooms=total_rooms,
        total_participants=total_participants,
        pods=pod_stats
    )


@router.get("/rooms")
def get_all_rooms(db: Session = Depends(get_db)):
    """Get all active rooms"""
    rooms = db.query(Room).filter(Room.is_active == True).all()
    return {"rooms": rooms}


@router.get("/participants")
def get_all_participants(db: Session = Depends(get_db)):
    """Get all connected participants"""
    participants = db.query(Participant).filter(Participant.is_connected == True).all()
    return {"participants": participants}

