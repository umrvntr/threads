import re

SPAM_KEYWORDS = ["buy-now-link", "free-money", "crypto-scam"]

def validate_content(content: str) -> bool:
    if not content or len(content.strip()) == 0:
        return False
    
    if len(content) > 500:
        return False
    
    for word in SPAM_KEYWORDS:
        if word in content.lower():
            return False
            
    return True
