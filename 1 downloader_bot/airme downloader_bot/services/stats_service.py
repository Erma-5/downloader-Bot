import time
from typing import Dict, List, Any
from HELPERS.logger import logger

class DummyDB:
    def child(self, *args, **kwargs): return self
    def set(self, *args, **kwargs): pass
    def push(self, *args, **kwargs): return self
    def remove(self, *args, **kwargs): pass
    def get(self, *args, **kwargs): return None

db = DummyDB()

def fetch_active_users(limit: int = 10, minutes: int | None = None) -> Dict[str, Any]: return {}
def fetch_top_downloaders(period: str, limit: int = 10) -> List[Dict[str, Any]]: return []
def fetch_top_domains(period: str, limit: int = 10) -> List[Dict[str, Any]]: return []
def fetch_top_countries(period: str, limit: int = 10) -> List[Dict[str, Any]]: return []
def fetch_gender_stats(period: str) -> List[Dict[str, Any]]: return []
def fetch_age_stats(period: str) -> List[Dict[str, Any]]: return []
def fetch_top_nsfw_users(limit: int = 10) -> List[Dict[str, Any]]: return []
def fetch_top_nsfw_domains(limit: int = 10) -> List[Dict[str, Any]]: return []
def fetch_top_playlist_users(limit: int = 10) -> List[Dict[str, Any]]: return []
def fetch_power_users(min_urls: int = 10, days: int = 7, limit: int = 10) -> List[Dict[str, Any]]: return []
def fetch_blocked_users(limit: int = 50) -> List[Dict[str, Any]]: return []
def fetch_user_history(user_id: int, period: str = "all", limit: int = 100) -> List[Dict[str, Any]]: return []
def fetch_recent_channel_events(hours: int = 48, limit: int = 100) -> List[Dict[str, Any]]: return []
def block_user(user_id: int, reason: str = "manual") -> None: pass
def unblock_user(user_id: int) -> None: pass
