import redis.asyncio as redis
from typing import List, Optional
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class LoadBalancerService:
    """Service for load balancing across LiveKit pods"""
    
    def __init__(self):
        self.pods = settings.livekit_pods
        self.redis_client: Optional[redis.Redis] = None
        self._current_host_index = 0
        
    async def initialize(self):
        """Initialize Redis connection"""
        self.redis_client = await redis.from_url(settings.redis_url)
        
    async def close(self):
        """Close Redis connection"""
        if self.redis_client:
            await self.redis_client.close()
    
    def get_optimal_host_pod(self) -> str:
        """
        Get the optimal pod for hosting a new room.
        Uses round-robin distribution for simplicity.
        """
        pod = self.pods[self._current_host_index % len(self.pods)]
        self._current_host_index += 1
        logger.info(f"Selected host pod: {pod}")
        return pod
    
    async def get_optimal_viewer_pod(self, room_name: str, current_viewer_pods: List[str]) -> str:
        """
        Get the optimal pod for a viewer to connect to.
        Distributes viewers evenly across all available pods.
        """
        if not current_viewer_pods:
            # First viewer - use all pods
            current_viewer_pods = self.pods.copy()
        
        # Get viewer counts from Redis for each pod
        viewer_counts = {}
        for pod in current_viewer_pods:
            key = f"room:{room_name}:pod:{pod}:viewers"
            count = await self.redis_client.get(key)
            viewer_counts[pod] = int(count) if count else 0
        
        # Select pod with least viewers
        optimal_pod = min(viewer_counts.items(), key=lambda x: x[1])[0]
        
        # Increment viewer count
        key = f"room:{room_name}:pod:{optimal_pod}:viewers"
        await self.redis_client.incr(key)
        
        logger.info(f"Selected viewer pod: {optimal_pod} for room: {room_name}")
        return optimal_pod
    
    async def decrement_viewer_count(self, room_name: str, pod_url: str):
        """Decrement viewer count when a viewer disconnects"""
        key = f"room:{room_name}:pod:{pod_url}:viewers"
        count = await self.redis_client.get(key)
        if count and int(count) > 0:
            await self.redis_client.decr(key)
    
    def to_external_url(self, internal_url: str) -> str:
        """Convert internal pod URL to external browser-accessible URL"""
        return settings.get_external_url(internal_url)
    
    def to_internal_url(self, external_url: str) -> str:
        """Convert external URL to internal pod URL"""
        return settings.get_internal_url(external_url)
    
    async def get_pod_stats(self) -> dict:
        """Get statistics for all pods"""
        stats = []
        for pod in self.pods:
            # In a real implementation, you would query the LiveKit API
            # For now, return basic stats
            stats.append({
                "pod_url": pod,
                "external_url": self.to_external_url(pod),
                "status": "healthy"
            })
        return stats


# Global instance
load_balancer = LoadBalancerService()

