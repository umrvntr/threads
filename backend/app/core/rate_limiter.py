import time
from collections import defaultdict

class RateLimiter:
    def __init__(self, requests_limit: int = 5, window_seconds: int = 60):
        self.requests_limit = requests_limit
        self.window_seconds = window_seconds
        self.history = defaultdict(list)

    def is_allowed(self, user_id: str) -> bool:
        now = time.time()
        # Clean up old timestamps
        self.history[user_id] = [t for t in self.history[user_id] if now - t < self.window_seconds]
        
        if len(self.history[user_id]) < self.requests_limit:
            self.history[user_id].append(now)
            return True
        
        return False
