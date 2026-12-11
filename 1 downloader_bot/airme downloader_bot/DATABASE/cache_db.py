import os
import hashlib
from HELPERS.logger import logger
from CONFIG.config import Config
from DATABASE import sqlite_db

# Dummy DB class for legacy Firebase compatibility
class DummyDB:
    def child(self, *args, **kwargs): return self
    def set(self, *args, **kwargs): pass
    def update(self, *args, **kwargs): pass
    def push(self, *args, **kwargs): return self
    def remove(self, *args, **kwargs): pass
    def get(self, *args, **kwargs): return self
    def val(self, *args, **kwargs): return {}
    def each(self, *args, **kwargs): return []
    def key(self, *args, **kwargs): return None

db = DummyDB()

def get_url_hash(url: str) -> str:
    """Returns a hash of the URL for use as a cache key."""
    return hashlib.md5(url.encode()).hexdigest()

def encode_playlist_cache_index(index: int) -> str:
    """Encode playlist index for cache storage."""
    return str(int(index))

# --- Video Cache ---

def save_to_video_cache(url: str, quality_key: str, message_ids: list, clear: bool = False, original_text: str = None, user_id: int = None):
    """Saves message IDs to SQLite video cache."""
    url_hash = get_url_hash(url)
    if clear:
        sqlite_db.clear_video_cache(url_hash, quality_key)
        logger.info(f"🗑️ Cleared video cache: {url_hash} ({quality_key})")
        return

    if not message_ids:
        return

    ids_string = ",".join(map(str, message_ids))
    sqlite_db.save_video(url_hash, quality_key, ids_string)
    logger.info(f"✅ Saved to video cache: {url_hash} ({quality_key}) -> {ids_string}")

def get_cached_message_ids(url: str, quality_key: str) -> list:
    """Retrieves cached message IDs for a video."""
    url_hash = get_url_hash(url)
    ids_string = sqlite_db.get_video(url_hash, quality_key)
    if ids_string:
        return [int(msg_id) for msg_id in ids_string.split(',')]
    return None

def get_cached_qualities(url: str) -> set:
    """Returns all cached qualities for a URL."""
    url_hash = get_url_hash(url)
    return set(sqlite_db.get_all_qualities(url_hash))

# --- Playlist Cache ---

def save_to_playlist_cache(playlist_url: str, quality_key: str, video_indices: list, message_ids: list, clear: bool = False, **kwargs):
    """Saves playlist videos to SQLite cache."""
    url_hash = get_url_hash(playlist_url)
    if clear:
        sqlite_db.clear_playlist_cache(url_hash, quality_key)
        return

    for idx, msg_id in zip(video_indices, message_ids):
        sqlite_db.save_playlist_video(url_hash, quality_key, int(idx), str(msg_id))
    logger.info(f"✅ Saved {len(video_indices)} videos to playlist cache: {url_hash} ({quality_key})")

def get_cached_playlist_videos(playlist_url: str, quality_key: str, requested_indices: list) -> dict:
    """Retrieves cached videos for a playlist."""
    url_hash = get_url_hash(playlist_url)
    cached = sqlite_db.get_playlist_videos(url_hash, quality_key, requested_indices)
    return {int(k): int(v) for k, v in cached.items()}

def get_cached_playlist_qualities(playlist_url: str) -> set:
    """Returns all cached qualities for a playlist."""
    url_hash = get_url_hash(playlist_url)
    return set(sqlite_db.get_playlist_qualities(url_hash))

def get_cached_playlist_count(playlist_url: str, quality_key: str, indices: list = None) -> int:
    """Returns the number of cached videos in a playlist."""
    url_hash = get_url_hash(playlist_url)
    cached = sqlite_db.get_playlist_videos(url_hash, quality_key, indices)
    return len(cached)

# --- Image Cache ---

def save_to_image_cache(url: str, post_index: int, message_ids: list):
    """Saves image post message IDs to SQLite cache."""
    url_hash = get_url_hash(url)
    ids_string = ",".join(map(str, message_ids))
    sqlite_db.save_image_post(url_hash, post_index, ids_string)
    logger.info(f"✅ Saved image post to cache: {url_hash} (index {post_index})")

def get_cached_image_posts(url: str, requested_indices: list = None) -> dict:
    """Retrieves cached image posts."""
    url_hash = get_url_hash(url)
    cached = sqlite_db.get_image_posts(url_hash, requested_indices)
    result = {}
    for k, v in cached.items():
        result[int(k)] = [int(msg_id) for msg_id in v.split(',')]
    return result

def get_cached_image_post_indices(url: str) -> set:
    """Returns all cached post indices for an image URL."""
    url_hash = get_url_hash(url)
    cached = sqlite_db.get_image_posts(url_hash)
    return set(cached.keys())

# --- Legacy/Cleanup Stubs ---
# These are kept for compatibility with any calling code but are now no-ops

def load_firebase_cache(): pass
def reload_firebase_cache(): return True
def start_auto_cache_reloader(): pass
def stop_auto_cache_reloader(): pass
def close_all_firebase_connections(): pass
def db_child_by_path(db_obj, path):
    """Stub for legacy Firebase db_child_by_path."""
    return db_obj

def auto_cache_command(app, message): pass

def write_logs(user_id, action, detail=None):
    """Stub for legacy Firebase write_logs, redirects to local logger."""
    logger.info(f"📝 [STUB-LOG] User {user_id}: {action} | {detail}")

def is_user_blocked(user_id):
    """Stub for legacy Firebase is_user_blocked, returns False by default."""
    return False
