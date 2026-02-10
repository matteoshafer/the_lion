"""
Posting Schedule Configuration for The Lion

Defines when and how often The Lion posts across platforms.
"""

SCHEDULE_CONFIG = {
    "twitter": {
        # Scheduled content times (UTC)
        # The Lion posts at strategic times with jitter for naturalness
        "scheduled_posts": [
            {
                "name": "morning_motivation",
                "hour": 13,  # 8 AM EST
                "minute": 30,
                "jitter_minutes": 15,
                "content_type": "motivation",
                "mood": "roaring"
            },
            {
                "name": "market_open",
                "hour": 14,  # 9 AM EST
                "minute": 30,
                "jitter_minutes": 20,
                "content_type": "market_observation",
                "mood": "prowling"
            },
            {
                "name": "midday",
                "hour": 17,  # 12 PM EST
                "minute": 0,
                "jitter_minutes": 30,
                "content_type": "community",
                "mood": "hunting"
            },
            {
                "name": "afternoon",
                "hour": 20,  # 3 PM EST
                "minute": 0,
                "jitter_minutes": 30,
                "content_type": "market_observation",
                "mood": "prowling"
            },
            {
                "name": "evening",
                "hour": 23,  # 6 PM EST
                "minute": 30,
                "jitter_minutes": 20,
                "content_type": "motivation",
                "mood": "roaring"
            },
            {
                "name": "night",
                "hour": 3,  # 10 PM EST
                "minute": 0,
                "jitter_minutes": 30,
                "content_type": "wisdom",
                "mood": "resting"
            }
        ],

        # Mention checking interval
        "mention_check_interval_minutes": 3,

        # Token update check interval
        "token_check_interval_hours": 1,

        # Engagement limits per day
        "max_replies_per_day": 30,
        "max_quote_tweets_per_day": 5,
        "max_likes_per_day": 50
    },

    "telegram": {
        # Scheduled announcements
        "scheduled_announcements": [
            {
                "name": "daily_roar",
                "hour": 14,  # 9 AM EST
                "minute": 0,
                "jitter_minutes": 10,
                "content_type": "motivation"
            },
            {
                "name": "evening_summary",
                "hour": 0,  # 7 PM EST
                "minute": 0,
                "jitter_minutes": 15,
                "content_type": "daily_summary"
            }
        ],

        # Response settings
        "response_chance": 0.3,  # 30% chance to respond to non-mention messages
        "max_responses_per_hour": 10
    },

    "discord": {
        # Scheduled posts
        "scheduled_posts": [
            {
                "name": "daily_wisdom",
                "hour": 15,  # 10 AM EST
                "minute": 0,
                "jitter_minutes": 20,
                "channel": "lion-wisdom",
                "content_type": "wisdom"
            }
        ],

        # Response settings
        "response_to_mentions": True,
        "max_responses_per_hour": 20
    },

    # Token milestone check interval
    "token_metrics_interval_seconds": 60,

    # Cross-platform announcement delay (stagger posts)
    "cross_post_delay_seconds": 30
}
