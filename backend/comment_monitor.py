#!/usr/bin/env python3
"""
Comment Monitor - Watch your posts for new comments
"""

import time
import sys
from direct_bot import DirectThreadsBot

def monitor_comments(post_ids, interval=60):
    """Monitor posts for new comments"""
    bot = DirectThreadsBot()
    seen_comments = {post_id: set() for post_id in post_ids}
    
    print(f"[+] Monitoring {len(post_ids)} posts for new comments")
    print(f"[+] Checking every {interval} seconds")
    print(f"[+] Press Ctrl+C to stop\n")
    
    try:
        while True:
            for post_id in post_ids:
                result = bot.get_comments(post_id, limit=10)
                
                if result.get('success'):
                    comments = result.get('comments', [])
                    
                    for comment in comments:
                        comment_id = comment.get('pk', '')
                        
                        if comment_id not in seen_comments[post_id]:
                            # New comment found!
                            user = comment.get('user', {})
                            username = user.get('username', 'unknown')
                            text = comment.get('text', '')
                            
                            print(f"\n🔔 NEW COMMENT on post {post_id}!")
                            print(f"   @{username}: {text}")
                            print(f"   Comment ID: {comment_id}\n")
                            
                            seen_comments[post_id].add(comment_id)
            
            print(f"[{time.strftime('%H:%M:%S')}] Checked all posts. Waiting {interval}s...")
            time.sleep(interval)
    
    except KeyboardInterrupt:
        print("\n\n[+] Monitoring stopped")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("""
Comment Monitor
===============

Usage:
    python comment_monitor.py POST_ID1 [POST_ID2 ...] [--interval SECONDS]

Examples:
    python comment_monitor.py 3811414973726087851
    python comment_monitor.py 123456 789012 --interval 120
        """)
        sys.exit(0)
    
    # Parse arguments
    post_ids = []
    interval = 60
    
    i = 1
    while i < len(sys.argv):
        if sys.argv[i] == '--interval':
            interval = int(sys.argv[i+1])
            i += 2
        else:
            post_ids.append(sys.argv[i])
            i += 1
    
    if not post_ids:
        print("Error: Please specify at least one post ID")
        sys.exit(1)
    
    monitor_comments(post_ids, interval)
