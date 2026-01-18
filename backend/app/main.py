from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import logging
import sys
import os
import random
import asyncio
import json

# Ensure we can import direct_bot from parent directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from direct_bot import DirectThreadsBot
except ImportError:
    # Fallback for when running from different contexts
    sys.path.append(".")
    from direct_bot import DirectThreadsBot

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Threads Bot API")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize bot as None - will be created after login
bot = None
SESSION_FILE = ".threads_session.json"

class PostRequest(BaseModel):
    text: str

class CommentRequest(BaseModel):
    post_id: str
    text: str

class AIRequest(BaseModel):
    prompt: str
    tone: str = "casual"

class LoginRequest(BaseModel):
    username: str
    password: str

def initialize_bot():
    """Initialize bot from session file"""
    global bot
    try:
        bot = DirectThreadsBot(session_file=SESSION_FILE)
        logger.info(f"Bot initialized successfully for {bot.username}")
        return True
    except Exception as e:
        logger.error(f"Failed to initialize bot: {e}")
        bot = None
        return False

# Try to initialize bot on startup if session exists
if os.path.exists(SESSION_FILE):
    initialize_bot()

@app.post("/api/login")
async def login(req: LoginRequest):
    """Authenticate user with Threads credentials"""
    global bot

    try:
        # Import instagrapi for authentication
        from instagrapi import Client

        logger.info(f"Login attempt for username: {req.username}")

        # Create instagrapi client
        cl = Client()
        cl.device_settings = {
            "app_version": "313.0.0.33.376",
            "android_version": 34,
            "android_release": "14",
            "dpi": "440dpi",
            "resolution": "1080x2262",
            "manufacturer": "Google",
            "device": "cheetah",
            "model": "Pixel 7 Pro",
            "cpu": "arm64-v8a",
            "version_code": "550756070"
        }

        # Authenticate
        login_success = cl.login(req.username, req.password)
        if not login_success:
            raise HTTPException(status_code=401, detail="Invalid username or password")

        user_id = cl.user_id
        logger.info(f"Login successful! User ID: {user_id}")

        # Extract cookies and token
        cookie_dict = {}
        cookie_dict.update(cl.public.cookies)
        cookie_dict.update(cl.private.cookies)

        # Extract token from authorization header
        token = None
        try:
            auth_header = cl.private.headers.get('Authorization', '')
            if "Bearer IGT:2:" in auth_header:
                token = auth_header.split("Bearer IGT:2:")[-1]
        except Exception:
            pass

        # Save session
        settings = cl.get_settings()
        settings['cookies'] = cookie_dict

        session_data = {
            "username": req.username,
            "token": token,
            "user_id": user_id,
            "settings": settings
        }

        with open(SESSION_FILE, "w") as f:
            json.dump(session_data, f)

        logger.info(f"Session saved to {SESSION_FILE}")

        # Initialize bot with new session
        if not initialize_bot():
            raise HTTPException(status_code=500, detail="Failed to initialize bot after login")

        return {
            "success": True,
            "username": req.username,
            "message": "Login successful"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")

@app.post("/api/logout")
async def logout():
    """Logout and clear session"""
    global bot

    try:
        # Clear bot instance
        bot = None

        # Remove session file
        if os.path.exists(SESSION_FILE):
            os.remove(SESSION_FILE)
            logger.info("Session file removed")

        return {
            "success": True,
            "message": "Logged out successfully"
        }
    except Exception as e:
        logger.error(f"Logout error: {e}")
        raise HTTPException(status_code=500, detail=f"Logout failed: {str(e)}")

@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "bot_status": "connected" if bot else "disconnected",
        "username": bot.username if bot else None
    }

@app.post("/api/posts")
async def create_post(req: PostRequest):
    if not bot:
        raise HTTPException(status_code=503, detail="Bot not initialized")
    
    # Run in thread pool to avoid blocking
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, bot.post, req.text)
    
    if not result.get('success'):
        raise HTTPException(status_code=500, detail=result.get('error', 'Unknown error'))
        
    return result

@app.post("/api/comments")
async def create_comment(req: CommentRequest):
    if not bot:
        raise HTTPException(status_code=503, detail="Bot not initialized")
        
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, bot.reply_to_comment, req.post_id, req.text)
    
    if not result.get('success'):
        raise HTTPException(status_code=500, detail=result.get('error', 'Unknown error'))
        
    return result

@app.get("/api/posts/{post_id}/comments")
async def get_comments(post_id: str):
    if not bot:
        raise HTTPException(status_code=503, detail="Bot not initialized")
        
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, bot.get_comments, post_id)
    
    if not result.get('success'):
        raise HTTPException(status_code=500, detail=result.get('error', 'Unknown error'))
        
    return result

@app.get("/api/feed")
async def get_feed(limit: int = 20):
    if not bot:
        raise HTTPException(status_code=503, detail="Bot not initialized")
        
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, bot.get_user_feed, None, limit)
    
    if not result.get('success'):
        raise HTTPException(status_code=500, detail=result.get('error', 'Unknown error'))
        
    return result

@app.post("/api/ai/generate")
async def generate_content(req: AIRequest):
    """
    Simulated AI generation (Placeholders)
    In a real app, this would call OpenAI/Gemini
    """
    topic = req.prompt
    
    # Simple templates for "AI" generation
    templates = [
        f"Just thinking about {topic}... 💭 What are your thoughts?",
        f"Anyone else dealing with {topic} right now? 😅 #threads",
        f"Hot take: {topic} is actually amazing. 🔥",
        f"Can we talk about {topic}? It's a game changer.",
        f"Working on {topic} today! 🚀",
    ]
    
    # Simulate processing time
    await asyncio.sleep(1)
    
    return {
        "generated": [
            {"text": t, "tone": req.tone} 
            for t in random.sample(templates, 3)
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
