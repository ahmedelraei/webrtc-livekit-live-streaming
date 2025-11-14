from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://livekit_user:livekit_password@localhost:5432/livekit_db"
    
    # Redis
    redis_url: str = "redis://localhost:6379"
    
    # LiveKit
    livekit_api_key: str = "APIZkrTKsLnHJMp"
    livekit_api_secret: str = "wHqPfTVVvQKLWZxCqM8T9M5jHp7Kv3qPPH6yJFHrKJYQ3z8CdNwXyH2V4pLm8R7K"
    
    # LiveKit Pod URLs (internal for API calls)
    livekit_pod_1_url: str = "http://livekit-server-1:7880"
    livekit_pod_2_url: str = "http://livekit-server-2:7880"
    livekit_pod_3_url: str = "http://livekit-server-3:7880"
    
    # LiveKit Pod URLs (external for browser connections)
    livekit_pod_1_external: str = "ws://localhost:7880"
    livekit_pod_2_external: str = "ws://localhost:7890"
    livekit_pod_3_external: str = "ws://localhost:7900"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def livekit_pods(self) -> List[str]:
        """Get list of internal pod URLs"""
        return [
            self.livekit_pod_1_url,
            self.livekit_pod_2_url,
            self.livekit_pod_3_url,
        ]
    
    @property
    def livekit_pods_external(self) -> List[str]:
        """Get list of external pod URLs"""
        return [
            self.livekit_pod_1_external,
            self.livekit_pod_2_external,
            self.livekit_pod_3_external,
        ]
    
    def get_external_url(self, internal_url: str) -> str:
        """Convert internal URL to external URL"""
        mapping = {
            self.livekit_pod_1_url: self.livekit_pod_1_external,
            self.livekit_pod_2_url: self.livekit_pod_2_external,
            self.livekit_pod_3_url: self.livekit_pod_3_external,
        }
        return mapping.get(internal_url, internal_url)
    
    def get_internal_url(self, external_url: str) -> str:
        """Convert external URL to internal URL"""
        mapping = {
            self.livekit_pod_1_external: self.livekit_pod_1_url,
            self.livekit_pod_2_external: self.livekit_pod_2_url,
            self.livekit_pod_3_external: self.livekit_pod_3_url,
        }
        return mapping.get(external_url, external_url)


settings = Settings()

