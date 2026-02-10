"""
Memory Manager for The Lion

Maintains conversation context and post history for consistency.
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import Optional
import logging
from pathlib import Path

from config.settings import settings

logger = logging.getLogger(__name__)


class MemoryManager:
    """
    Manages The Lion's memory across sessions.

    Tracks:
    - Recent posts to avoid repetition
    - Conversation threads for context
    - Interaction history for engagement tracking
    """

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or settings.database.path
        self._init_database()

    def _init_database(self):
        """Initialize SQLite database for memory storage."""
        # Ensure directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Posts table - tracks all content The Lion has posted
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                post_type TEXT NOT NULL,
                content TEXT NOT NULL,
                post_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Conversations table - tracks threaded interactions
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                thread_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                user_message TEXT NOT NULL,
                lion_response TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Interactions table - tracks engagement metrics
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                user_id TEXT NOT NULL,
                interaction_type TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create indexes for faster queries
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_posts_platform ON posts(platform)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_posts_created ON posts(created_at)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_thread ON conversations(thread_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_interactions_user ON interactions(user_id)")

        conn.commit()
        conn.close()
        logger.info(f"Memory database initialized at {self.db_path}")

    def add_post(self, platform: str, post_type: str, content: str, post_id: Optional[str] = None):
        """Record a post The Lion has made."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO posts (platform, post_type, content, post_id) VALUES (?, ?, ?, ?)",
            (platform, post_type, content, post_id)
        )

        conn.commit()
        conn.close()
        logger.debug(f"Recorded {post_type} on {platform}")

    def get_recent_posts(self, platform: str, limit: int = 10, hours: int = 24) -> list:
        """Get recent posts to avoid repetition."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cutoff = datetime.now() - timedelta(hours=hours)

        cursor.execute("""
            SELECT content, post_type, created_at
            FROM posts
            WHERE platform = ? AND created_at > ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (platform, cutoff.isoformat(), limit))

        posts = [dict(row) for row in cursor.fetchall()]
        conn.close()

        return posts

    def add_conversation(
        self,
        platform: str,
        thread_id: str,
        user_id: str,
        user_message: str,
        lion_response: Optional[str] = None
    ):
        """Record a conversation interaction."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO conversations (platform, thread_id, user_id, user_message, lion_response)
            VALUES (?, ?, ?, ?, ?)
        """, (platform, thread_id, user_id, user_message, lion_response))

        conn.commit()
        conn.close()

    def get_conversation_thread(self, thread_id: str, limit: int = 10) -> list:
        """Get conversation history for a thread."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT user_id, user_message, lion_response, created_at
            FROM conversations
            WHERE thread_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (thread_id, limit))

        messages = [dict(row) for row in cursor.fetchall()]
        conn.close()

        return list(reversed(messages))  # Chronological order

    def record_interaction(self, platform: str, user_id: str, interaction_type: str):
        """Record an interaction for rate limiting and tracking."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO interactions (platform, user_id, interaction_type)
            VALUES (?, ?, ?)
        """, (platform, user_id, interaction_type))

        conn.commit()
        conn.close()

    def get_user_interaction_count(self, platform: str, user_id: str, hours: int = 1) -> int:
        """Get how many times we've interacted with a user recently."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cutoff = datetime.now() - timedelta(hours=hours)

        cursor.execute("""
            SELECT COUNT(*) FROM interactions
            WHERE platform = ? AND user_id = ? AND created_at > ?
        """, (platform, user_id, cutoff.isoformat()))

        count = cursor.fetchone()[0]
        conn.close()

        return count

    def get_posts_count_today(self, platform: str) -> int:
        """Get how many posts we've made today on a platform."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

        cursor.execute("""
            SELECT COUNT(*) FROM posts
            WHERE platform = ? AND created_at > ?
        """, (platform, today.isoformat()))

        count = cursor.fetchone()[0]
        conn.close()

        return count

    def cleanup_old_data(self, days: int = 30):
        """Remove data older than specified days."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cutoff = datetime.now() - timedelta(days=days)

        cursor.execute("DELETE FROM posts WHERE created_at < ?", (cutoff.isoformat(),))
        cursor.execute("DELETE FROM conversations WHERE created_at < ?", (cutoff.isoformat(),))
        cursor.execute("DELETE FROM interactions WHERE created_at < ?", (cutoff.isoformat(),))

        deleted = cursor.rowcount
        conn.commit()
        conn.close()

        logger.info(f"Cleaned up {deleted} old records")
        return deleted
