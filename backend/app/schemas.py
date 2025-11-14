from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class RoomCreate(BaseModel):
    room_name: str
    host_identity: str


class RoomResponse(BaseModel):
    room_name: str
    host_pod_url: str
    viewer_pods: List[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class TokenRequest(BaseModel):
    room_name: str
    participant_identity: str
    participant_type: str  # 'host' or 'viewer'


class TokenResponse(BaseModel):
    token: str
    server_url: str  # External URL for browser connection
    room_name: str
    participant_identity: str


class PodStats(BaseModel):
    pod_url: str
    room_count: int
    participant_count: int
    status: str


class StatsResponse(BaseModel):
    total_rooms: int
    total_participants: int
    pods: List[PodStats]

