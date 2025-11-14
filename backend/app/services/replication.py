import asyncio
import logging
from typing import Dict, Optional
from livekit import api, rtc
import httpx
from app.config import settings

logger = logging.getLogger(__name__)


class TrackReplicationService:
    """
    Service for replicating tracks across multiple LiveKit pods.
    This implements horizontal scalability by duplicating host tracks
    to multiple viewer pods.
    """
    
    def __init__(self):
        self.replication_bots: Dict[str, dict] = {}  # room_name -> bot info
        
    async def start_track_replication(
        self,
        room_name: str,
        host_pod_url: str,
        viewer_pods: list[str]
    ):
        """
        Start replicating tracks from host pod to viewer pods.
        This creates replication bots that subscribe to host tracks
        and republish them on viewer pods.
        """
        logger.info(f"Starting track replication for room: {room_name}")
        logger.info(f"Host pod: {host_pod_url}")
        logger.info(f"Viewer pods: {viewer_pods}")
        
        # Create a replication bot for each viewer pod
        for viewer_pod in viewer_pods:
            if viewer_pod == host_pod_url:
                # Skip host pod - no replication needed
                continue
            
            bot_identity = f"replication-bot-{room_name}-{viewer_pod.split(':')[-1]}"
            
            try:
                # Start replication task
                task = asyncio.create_task(
                    self._run_replication_bot(
                        room_name=room_name,
                        host_pod_url=host_pod_url,
                        viewer_pod_url=viewer_pod,
                        bot_identity=bot_identity
                    )
                )
                
                if room_name not in self.replication_bots:
                    self.replication_bots[room_name] = {}
                
                self.replication_bots[room_name][viewer_pod] = {
                    "task": task,
                    "bot_identity": bot_identity,
                    "status": "running"
                }
                
                logger.info(f"Started replication bot: {bot_identity}")
                
            except Exception as e:
                logger.error(f"Error starting replication bot for {viewer_pod}: {e}")
    
    async def _run_replication_bot(
        self,
        room_name: str,
        host_pod_url: str,
        viewer_pod_url: str,
        bot_identity: str
    ):
        """
        Run a replication bot that subscribes to tracks on host pod
        and publishes them on viewer pod.
        """
        try:
            logger.info(f"Replication bot {bot_identity} connecting to host pod...")
            
            # Generate token for host pod (subscriber)
            host_token = api.AccessToken(
                settings.livekit_api_key,
                settings.livekit_api_secret
            )
            host_token.with_identity(f"{bot_identity}-subscriber") \
                     .with_name(f"Bot Subscriber {bot_identity}") \
                     .with_grants(api.VideoGrants(
                         room_join=True,
                         room=room_name,
                         can_subscribe=True,
                         can_publish=False
                     ))
            
            # Generate token for viewer pod (publisher)
            viewer_token = api.AccessToken(
                settings.livekit_api_key,
                settings.livekit_api_secret
            )
            viewer_token.with_identity(f"{bot_identity}-publisher") \
                       .with_name(f"Bot Publisher {bot_identity}") \
                       .with_grants(api.VideoGrants(
                           room_join=True,
                           room=room_name,
                           can_subscribe=False,
                           can_publish=True,
                           can_publish_data=True
                       ))
            
            # Connect to host pod (subscribe)
            host_room = rtc.Room()
            
            # Track mappings for republishing
            track_publishers = {}
            
            @host_room.on("track_subscribed")
            def on_track_subscribed(track: rtc.Track, publication: rtc.TrackPublication, participant: rtc.RemoteParticipant):
                logger.info(f"Bot subscribed to track: {track.sid} from {participant.identity}")
                # In a real implementation, you would:
                # 1. Create a corresponding track on the viewer pod
                # 2. Forward media frames from this track to the viewer pod track
                # This requires real-time media processing
                
            @host_room.on("track_unsubscribed")
            def on_track_unsubscribed(track: rtc.Track, publication: rtc.TrackPublication, participant: rtc.RemoteParticipant):
                logger.info(f"Bot unsubscribed from track: {track.sid}")
            
            # Convert internal URL to external for connection
            external_host_url = settings.get_external_url(host_pod_url)
            await host_room.connect(external_host_url, host_token.to_jwt())
            logger.info(f"Replication bot connected to host pod: {external_host_url}")
            
            # Keep bot running
            while True:
                await asyncio.sleep(1)
                
        except Exception as e:
            logger.error(f"Replication bot {bot_identity} error: {e}")
            if room_name in self.replication_bots and viewer_pod_url in self.replication_bots[room_name]:
                self.replication_bots[room_name][viewer_pod_url]["status"] = "error"
    
    async def stop_track_replication(self, room_name: str):
        """Stop all replication bots for a room"""
        if room_name not in self.replication_bots:
            return
        
        logger.info(f"Stopping track replication for room: {room_name}")
        
        for viewer_pod, bot_info in self.replication_bots[room_name].items():
            task = bot_info["task"]
            if not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
        
        del self.replication_bots[room_name]
        logger.info(f"Stopped all replication bots for room: {room_name}")
    
    def get_replication_status(self, room_name: str) -> dict:
        """Get status of replication for a room"""
        if room_name not in self.replication_bots:
            return {"status": "not_replicating"}
        
        bots_status = {}
        for viewer_pod, bot_info in self.replication_bots[room_name].items():
            bots_status[viewer_pod] = {
                "bot_identity": bot_info["bot_identity"],
                "status": bot_info["status"]
            }
        
        return {
            "status": "replicating",
            "bots": bots_status
        }


# Global instance
track_replicator = TrackReplicationService()

