from sqlalchemy import Column, String, Integer, DateTime, Boolean, JSON
from sqlalchemy.sql import func
from app.database import Base


class Room(Base):
    """Room model for tracking LiveKit rooms"""
    __tablename__ = "rooms"
    
    id = Column(Integer, primary_key=True, index=True)
    room_name = Column(String, unique=True, index=True, nullable=False)
    host_pod_url = Column(String, nullable=False)  # Internal URL where host connects
    viewer_pods = Column(JSON, default=list)  # List of pod URLs serving viewers
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Participant(Base):
    """Participant model for tracking connections"""
    __tablename__ = "participants"
    
    id = Column(Integer, primary_key=True, index=True)
    room_name = Column(String, index=True, nullable=False)
    participant_identity = Column(String, nullable=False)
    participant_type = Column(String, nullable=False)  # 'host' or 'viewer'
    pod_url = Column(String, nullable=False)  # Pod URL this participant is connected to
    is_connected = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

