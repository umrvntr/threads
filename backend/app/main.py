from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import logging
import sys
import os
import random
import asyncio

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

# Initialize bot
try:
    bot = DirectThreadsBot(session_file=".threads_session.json")
except Exception as e:
    logger.warning(f"Failed to initialize bot: {e}")
    bot = None

class PostRequest(BaseModel):
    text: str

class CommentRequest(BaseModel):
    post_id: str
    text: str

class AIRequest(BaseModel):
    prompt: str
    tone: str = "casual"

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
