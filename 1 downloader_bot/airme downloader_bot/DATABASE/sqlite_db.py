import sqlite3
import os
import threading
from datetime import datetime
from HELPERS.logger import logger

# Database file path
DB_PATH = "DATABASE/bot_cache.db"

# Thread-local storage for database connections to ensure thread safety
_local = threading.local()

def get_db():
    """Get or create a thread-local SQLite connection."""
    if not hasattr(_local, "connection"):
        _local.connection = sqlite3.connect(DB_PATH, check_same_thread=False)
        _local.connection.row_factory = sqlite3.Row
    return _local.connection

def init_db():
    """Initialize the SQLite database and create tables if they don't exist."""
    db = get_db()
    cursor = db.cursor()
    
    # Video cache table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS video_cache (
            url_hash TEXT,
            quality_key TEXT,
            message_ids TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (url_hash, quality_key)
        )
    ''')
    
    # Playlist cache table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS playlist_cache (
            url_hash TEXT,
            quality_key TEXT,
            video_index INTEGER,
            message_id TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (url_hash, quality_key, video_index)
        )
    ''')
    
    # Image cache table (albums/posts)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS image_cache (
            url_hash TEXT,
            post_index INTEGER,
            message_ids TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (url_hash, post_index)
        )
    ''')
    
    # Add indexes for faster searching
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_video_url ON video_cache(url_hash)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_playlist_url ON playlist_cache(url_hash)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_image_url ON image_cache(url_hash)')
    
    db.commit()
    logger.info("✅ SQLite database initialized successfully")

def save_video(url_hash, quality_key, message_ids):
    """Save or update video cache."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO video_cache (url_hash, quality_key, message_ids, timestamp)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
    ''', (url_hash, quality_key, message_ids))
    db.commit()

def get_video(url_hash, quality_key):
    """Retrieve video message IDs from cache."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT message_ids FROM video_cache WHERE url_hash = ? AND quality_key = ?', (url_hash, quality_key))
    row = cursor.fetchone()
    return row['message_ids'] if row else None

def get_all_qualities(url_hash):
    """Get all cached qualities for a specific URL hash."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT quality_key FROM video_cache WHERE url_hash = ?', (url_hash,))
    return [row['quality_key'] for row in cursor.fetchall()]

def save_playlist_video(url_hash, quality_key, video_index, message_id):
    """Save a single video from a playlist to cache."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO playlist_cache (url_hash, quality_key, video_index, message_id, timestamp)
        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
    ''', (url_hash, quality_key, video_index, message_id))
    db.commit()

def get_playlist_videos(url_hash, quality_key, indices=None):
    """Retrieve cached playlist videos."""
    db = get_db()
    cursor = db.cursor()
    if indices:
        placeholders = ', '.join(['?'] * len(indices))
        query = f'SELECT video_index, message_id FROM playlist_cache WHERE url_hash = ? AND quality_key = ? AND video_index IN ({placeholders})'
        cursor.execute(query, (url_hash, quality_key, *indices))
    else:
        cursor.execute('SELECT video_index, message_id FROM playlist_cache WHERE url_hash = ? AND quality_key = ?', (url_hash, quality_key))
    
    return {row['video_index']: row['message_id'] for row in cursor.fetchall()}

def get_playlist_qualities(url_hash):
    """Get all cached qualities for a playlist."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT DISTINCT quality_key FROM playlist_cache WHERE url_hash = ?', (url_hash,))
    return [row['quality_key'] for row in cursor.fetchall()]

def save_image_post(url_hash, post_index, message_ids):
    """Save image post to cache."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO image_cache (url_hash, post_index, message_ids, timestamp)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
    ''', (url_hash, post_index, message_ids))
    db.commit()

def get_image_posts(url_hash, post_indices=None):
    """Retrieve image posts from cache."""
    db = get_db()
    cursor = db.cursor()
    if post_indices:
        placeholders = ', '.join(['?'] * len(post_indices))
        query = f'SELECT post_index, message_ids FROM image_cache WHERE url_hash = ? AND post_index IN ({placeholders})'
        cursor.execute(query, (url_hash, *post_indices))
    else:
        cursor.execute('SELECT post_index, message_ids FROM image_cache WHERE url_hash = ?', (url_hash,))
    
    return {row['post_index']: row['message_ids'] for row in cursor.fetchall()}

def clear_video_cache(url_hash, quality_key):
    """Clear video cache for a specific quality."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute('DELETE FROM video_cache WHERE url_hash = ? AND quality_key = ?', (url_hash, quality_key))
    db.commit()

def clear_playlist_cache(url_hash, quality_key):
    """Clear playlist cache for a specific quality."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute('DELETE FROM playlist_cache WHERE url_hash = ? AND quality_key = ?', (url_hash, quality_key))
    db.commit()

# Initialize DB on first import
init_db()
