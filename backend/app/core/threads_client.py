import os
import logging
import asyncio
from typing import Optional, List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    THREADS_USERNAME: str = "guest"
    THREADS_PASSWORD: str = "password"
    THREADS_MOCK_MODE: bool = True

    class Config:
        env_file = ".env"

settings = Settings()
logger = logging.getLogger(__name__)

class ThreadsClient:
    def __init__(self):
        self.username = settings.THREADS_USERNAME
        self.password = settings.THREADS_PASSWORD
        self.mock_mode = settings.THREADS_MOCK_MODE
        self.api = None
        self._is_logged_in = False
        
        if not self.mock_mode:
            logger.info(f"Initialized real ThreadsClient for {self.username}")
        else:
            logger.info("Initialized ThreadsClient in MOCK mode")

    async def _ensure_api(self):
        if self.mock_mode:
            return
        
        if self.api is None:
            try:
                # Lazy import to avoid SSL related crashes on module load (Windows issue)
                from threads_api.src.threads_api import ThreadsAPI
                self.api = ThreadsAPI(settings_path=None)
                
                # Device Spoofing: Inject a modern device signature (Verified Working)
                # This bypasses Meta's "unexpected_login_error" and "Logged Out" blocks
                self.api.settings.device_manufacturer = 'Google'
                self.api.settings.device_model = 'Pixel 7 Pro'
                self.api.settings.device_android_version = 34
                self.api.settings.device_android_release = '14'
                # Randomized device ID for fresh login
                self.api.settings.device_id = self.api.settings.generate_android_device_id()
                
                logger.info(f"ThreadsAPI library loaded with verified Pixel 7 Pro signature. Device ID: {self.api.settings.device_id}")
            except Exception as e:
                logger.error(f"Failed to load ThreadsAPI library (is it installed?): {e}")
                # Provide specific advice for Windows SSL issues
                if "SSL" in str(e) or "ASN1" in str(e):
                    logger.error("TIP: This SSL error on Windows is often caused by malformed certificates in the Windows Store.")
                raise

    async def _ensure_login(self):
        if self.mock_mode or self._is_logged_in:
            return
        
        await self._ensure_api()
        
        # Priority 1: Interactive Session Pack (.threads_session.json)
        if os.path.exists(".threads_session.json"):
            try:
                import json
                from yarl import URL
                with open(".threads_session.json", "r") as f:
                    data = json.load(f)
                
                # We need to manually sync cookies to the api's aiohttp session
                # because we are starting a fresh ThreadsAPI instance in the backend.
                session = self.api._auth_session._session
                # We saved it as 'cookies' (plural) in threads_app.py
                cookie_dict = data.get("settings", {}).get("cookies", {})
                csrftoken = cookie_dict.get('csrftoken', '')
                
                domains = ["https://i.instagram.com", "https://www.threads.net"]
                for domain in domains:
                    url = URL(domain)
                    for key, value in cookie_dict.items():
                        session.cookie_jar.update_cookies({key: value}, response_url=url)
                
                await self.api.set_logged_in_state(username=data['username'], token=data['token'], csrftoken=csrftoken)
                self._is_logged_in = True
                logger.info(f"Successfully loaded interactive session for {data['username']}")
                return
            except Exception as e:
                logger.warning(f"Failed to load .threads_session.json, falling back to basic login: {e}")

        # Priority 2: Basic Login / Token Cache
        try:
            await self.api.login(
                self.username, 
                self.password, 
                cached_token_path=".token"
            )
            self._is_logged_in = True
            logger.info("Successfully logged into Threads via basic/token flow")
        except Exception as e:
            logger.error(f"Failed to log into Threads: {e}")
            raise

    async def post(self, text: str) -> dict:
        if self.mock_mode:
            logger.info(f"[MOCK] Creating post: {text}")
            return {"status": "success", "id": "mock_post_123", "text": text}
        
        try:
            await self._ensure_login()
            result = await self.api.post(caption=text)
            if result:
                logger.info(f"Successfully posted to Threads: {text[:50]}...")
                return {"status": "success", "text": text}
            return {"status": "error", "message": "Failed to create post"}
        except Exception as e:
            logger.error(f"Error creating post: {e}")
            return {"status": "error", "message": str(e)}

    async def comment(self, post_id: str, text: str) -> dict:
        if self.mock_mode:
            logger.info(f"[MOCK] Creating comment on {post_id}: {text}")
            return {"status": "success", "id": "mock_comment_456", "text": text}
            
        try:
            await self._ensure_login()
            # In threads-api lib, reply is done via post with parent_post_id
            result = await self.api.post(caption=text, parent_post_id=post_id)
            if result:
                logger.info(f"Successfully commented on {post_id}")
                return {"status": "success", "post_id": post_id, "text": text}
            return {"status": "error", "message": "Failed to create comment"}
        except Exception as e:
            logger.error(f"Error creating comment: {e}")
            return {"status": "error", "message": str(e)}

    async def get_comments(self, post_id: str) -> dict:
        if self.mock_mode:
            logger.info(f"[MOCK] Fetching comments for {post_id}")
            return {
                "status": "success", 
                "comments": [
                    {"id": "c1", "text": "Cool post!", "author": "user1"},
                    {"id": "c2", "text": "I agree", "author": "user2"}
                ]
            }
            
        try:
            await self._ensure_login()
            # Fetch post and its replies
            post_data = await self.api.get_post(post_id)
            if post_data:
                return {"status": "success", "data": post_data}
            return {"status": "error", "message": "Failed to fetch comments"}
        except Exception as e:
            logger.error(f"Error fetching comments: {e}")
            return {"status": "error", "message": str(e)}

    async def close(self):
        if self.api and not self.mock_mode:
            await self.api.close_gracefully()
