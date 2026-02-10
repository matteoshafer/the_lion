"""
Twitter/X Client for The Lion

Wraps the Tweepy library for Twitter API v2 interactions.
"""

import tweepy
from typing import Optional, List
import logging
import asyncio

from config.settings import settings

logger = logging.getLogger(__name__)


class LionTwitterClient:
    """
    Twitter API v2 client for The Lion.

    Handles:
    - Posting tweets and replies
    - Fetching mentions
    - Engagement (likes, retweets)
    - Rate limiting
    """

    def __init__(self):
        self.settings = settings.twitter

        # API v2 client for most operations
        self.client = tweepy.Client(
            consumer_key=self.settings.api_key,
            consumer_secret=self.settings.api_secret,
            access_token=self.settings.access_token,
            access_token_secret=self.settings.access_secret,
            bearer_token=self.settings.bearer_token,
            wait_on_rate_limit=True
        )

        # API v1.1 for media uploads (v2 doesn't support media yet fully)
        auth = tweepy.OAuth1UserHandler(
            self.settings.api_key,
            self.settings.api_secret,
            self.settings.access_token,
            self.settings.access_secret
        )
        self.api_v1 = tweepy.API(auth, wait_on_rate_limit=True)

        self.user_id = None
        self._init_user_id()

    def _init_user_id(self):
        """Get the authenticated user's ID."""
        try:
            me = self.client.get_me()
            if me.data:
                self.user_id = me.data.id
                logger.info(f"Authenticated as user ID: {self.user_id}")
        except Exception as e:
            logger.error(f"Failed to get user ID: {e}")

    async def post_tweet(
        self,
        text: str,
        reply_to: Optional[str] = None,
        quote_tweet_id: Optional[str] = None
    ) -> Optional[dict]:
        """
        Post a tweet.

        Args:
            text: Tweet content (max 280 chars)
            reply_to: Tweet ID to reply to
            quote_tweet_id: Tweet ID to quote

        Returns:
            Tweet data if successful, None if failed
        """
        try:
            response = await asyncio.to_thread(
                self.client.create_tweet,
                text=text,
                in_reply_to_tweet_id=reply_to,
                quote_tweet_id=quote_tweet_id
            )

            if response.data:
                tweet_id = response.data['id']
                logger.info(f"Posted tweet: {tweet_id}")
                return {
                    "id": tweet_id,
                    "text": text
                }
            return None

        except tweepy.TweepyException as e:
            logger.error(f"Failed to post tweet: {e}")
            return None

    async def get_mentions(
        self,
        since_id: Optional[str] = None,
        max_results: int = 20
    ) -> List[dict]:
        """
        Get recent mentions.

        Args:
            since_id: Only get mentions after this tweet ID
            max_results: Maximum mentions to fetch

        Returns:
            List of mention data
        """
        if not self.user_id:
            logger.error("User ID not initialized")
            return []

        try:
            response = await asyncio.to_thread(
                self.client.get_users_mentions,
                id=self.user_id,
                since_id=since_id,
                max_results=max_results,
                tweet_fields=['author_id', 'conversation_id', 'created_at', 'text'],
                expansions=['author_id']
            )

            mentions = []
            if response.data:
                # Build user lookup from includes
                users = {}
                if response.includes and 'users' in response.includes:
                    users = {u.id: u for u in response.includes['users']}

                for tweet in response.data:
                    author = users.get(tweet.author_id)
                    mentions.append({
                        "id": tweet.id,
                        "text": tweet.text,
                        "author_id": tweet.author_id,
                        "author_username": author.username if author else None,
                        "conversation_id": tweet.conversation_id,
                        "created_at": tweet.created_at
                    })

            return mentions

        except tweepy.TweepyException as e:
            logger.error(f"Failed to get mentions: {e}")
            return []

    async def reply_to_tweet(self, tweet_id: str, text: str) -> Optional[dict]:
        """Reply to a specific tweet."""
        return await self.post_tweet(text=text, reply_to=tweet_id)

    async def like_tweet(self, tweet_id: str) -> bool:
        """Like a tweet."""
        try:
            await asyncio.to_thread(
                self.client.like,
                tweet_id=tweet_id
            )
            logger.info(f"Liked tweet: {tweet_id}")
            return True
        except tweepy.TweepyException as e:
            logger.error(f"Failed to like tweet: {e}")
            return False

    async def retweet(self, tweet_id: str) -> bool:
        """Retweet a tweet."""
        try:
            await asyncio.to_thread(
                self.client.retweet,
                tweet_id=tweet_id
            )
            logger.info(f"Retweeted: {tweet_id}")
            return True
        except tweepy.TweepyException as e:
            logger.error(f"Failed to retweet: {e}")
            return False

    async def search_tweets(
        self,
        query: str,
        max_results: int = 10
    ) -> List[dict]:
        """
        Search for tweets.

        Args:
            query: Search query
            max_results: Maximum results to return

        Returns:
            List of tweet data
        """
        try:
            response = await asyncio.to_thread(
                self.client.search_recent_tweets,
                query=query,
                max_results=max_results,
                tweet_fields=['author_id', 'created_at', 'public_metrics']
            )

            tweets = []
            if response.data:
                for tweet in response.data:
                    tweets.append({
                        "id": tweet.id,
                        "text": tweet.text,
                        "author_id": tweet.author_id,
                        "metrics": tweet.public_metrics
                    })

            return tweets

        except tweepy.TweepyException as e:
            logger.error(f"Failed to search tweets: {e}")
            return []

    async def get_tweet(self, tweet_id: str) -> Optional[dict]:
        """Get a specific tweet by ID."""
        try:
            response = await asyncio.to_thread(
                self.client.get_tweet,
                id=tweet_id,
                tweet_fields=['author_id', 'conversation_id', 'text', 'created_at'],
                expansions=['author_id']
            )

            if response.data:
                return {
                    "id": response.data.id,
                    "text": response.data.text,
                    "author_id": response.data.author_id,
                    "conversation_id": response.data.conversation_id
                }
            return None

        except tweepy.TweepyException as e:
            logger.error(f"Failed to get tweet: {e}")
            return None
