#!/usr/bin/env python3
"""
Direct HTTP Threads Bot - Simplified version
Uses the mobile Instagram API (which Threads is built on)
"""

import os
import json
import requests
import time
import uuid
from typing import Optional, Dict, List
from datetime import datetime

class DirectThreadsBot:
    """Direct HTTP client for Threads using Instagram's private API"""
    
    def __init__(self, session_file: str = ".threads_session.json"):
        """Load session from file"""
        print("[+] Loading session...")
        
        if not os.path.exists(session_file):
            raise FileNotFoundError(
                f"Session file {session_file} not found.\n"
                "Run 'python threads_app.py' first to authenticate."
            )
        
        with open(session_file, 'r') as f:
            data = json.load(f)
        
        self.username = data.get('username')
        self.user_id = str(data.get('user_id'))
        self.token = data.get('token')
        
        # Get cookies from session
        cookies = data.get('settings', {}).get('cookies', {})
        
        # Create requests session
        self.session = requests.Session()
        
        # Set cookies for Instagram domains
        for name, value in cookies.items():
            self.session.cookies.set(name, value, domain='.instagram.com')
        
        # Instagram mobile app headers
        self.session.headers.update({
            'User-Agent': 'Barcelona 289.0.0.77.109 Android',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'Accept-Language': 'en-US',
            'X-IG-App-ID': '238260118697367',
            'Authorization': f'Bearer IGT:2:{self.token}',
        })
        
        # Add CSRF token if available
        csrf_token = cookies.get('csrftoken', '')
        if csrf_token:
            self.session.headers['X-CSRFToken'] = csrf_token
        
        print(f"[+] Session loaded for {self.username}")
        print(f"[+] User ID: {self.user_id}")
        print(f"[+] Auth Token: {self.token[:20]}...")
        print(f"[+] CSRF Token: {csrf_token[:10]}..." if csrf_token else "[!] No CSRF token")
    
    def post(self, text: str) -> Dict:
        """
        Post to Threads using Instagram's text post API
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"\n[{timestamp}] Attempting to post: {text[:50]}...")
        
        # Use Instagram's text post creation endpoint
        url = "https://i.instagram.com/api/v1/media/configure_text_only_post/"
        
        # Generate client context (required)
        client_context = str(uuid.uuid4())
        
        payload = {
            'text_post_app_info': json.dumps({
                'reply_control': 0  # 0 = everyone can reply
            }),
            'caption': text,
            'publish_mode': 'text_post',
            '_uid': self.user_id,
            'device_id': 'android-' + uuid.uuid4().hex[:16],
            '_uuid': str(uuid.uuid4()),
            'client_context': client_context,
        }
        
        try:
            response = self.session.post(url, data=payload, timeout=30)
            
            # Try to parse response
            try:
                result = response.json()
                
                if result.get('status') == 'ok':
                    media = result.get('media', {})
                    media_id = media.get('media_id', media.get('id', 'unknown'))
                    text_info = media.get('text_post_app_info', {})
                    
                    print(f"\n[{timestamp}] ✅ SUCCESS!")
                    print(f"[{timestamp}] Posted: {text}")
                    print(f"[{timestamp}] Media ID: {media_id}")
                    
                    if text_info:
                        print(f"[{timestamp}] Reply count: {text_info.get('direct_reply_count', 0)}")
                        print(f"[{timestamp}] Can reply: {text_info.get('can_reply', False)}")
                    
                    return {'success': True, 'media_id': media_id, 'text': text}
                else:
                    error_msg = result.get('message', result.get('error_title', 'Unknown error'))
                    print(f"\n[{timestamp}] ❌ API Error: {error_msg}")
                    print(f"[DEBUG] Full response: {json.dumps(result, indent=2)[:500]}")
                    return {'success': False, 'error': error_msg}
                    
            except json.JSONDecodeError:
                print(f"\n[{timestamp}] ❌ Invalid JSON response")
                print(f"[DEBUG] Response (first 300): {response.text[:300]}")
                return {'success': False, 'error': 'Invalid JSON response'}
            
        except Exception as e:
            print(f"\n[{timestamp}] ❌ Exception: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_comments(self, post_id: str, limit: int = 50) -> Dict:
        """
        Fetch comments for a given post
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"\n[{timestamp}] Fetching comments for post {post_id}...")
        
        url = f"https://i.instagram.com/api/v1/media/{post_id}/comments/"
        
        try:
            response = self.session.get(url, timeout=30)
            
            try:
                result = response.json()
                
                if result.get('status') == 'ok':
                    comments = result.get('comments', [])
                    print(f"\n[{timestamp}] ✅ Found {len(comments)} comments")
                    
                    # Format and display comments
                    for i, comment in enumerate(comments[:limit], 1):
                        user = comment.get('user', {})
                        username = user.get('username', 'unknown')
                        text = comment.get('text', '')
                        comment_id = comment.get('pk', '')
                        
                        print(f"\n{i}. @{username} (ID: {comment_id})")
                        print(f"   {text}")
                    
                    return {
                        'success': True,
                        'count': len(comments),
                        'comments': comments[:limit]
                    }
                else:
                    error_msg = result.get('message', 'Unknown error')
                    print(f"\n[{timestamp}] ❌ API Error: {error_msg}")
                    return {'success': False, 'error': error_msg}
                    
            except json.JSONDecodeError:
                print(f"\n[{timestamp}] ❌ Invalid JSON response")
                return {'success': False, 'error': 'Invalid JSON response'}
            
        except Exception as e:
            print(f"\n[{timestamp}] ❌ Exception: {e}")
            return {'success': False, 'error': str(e)}
    
    def reply_to_comment(self, post_id: str, text: str, parent_comment_id: Optional[str] = None) -> Dict:
        """
        Reply to a post or comment
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if parent_comment_id:
            print(f"\n[{timestamp}] Replying to comment {parent_comment_id}...")
        else:
            print(f"\n[{timestamp}] Commenting on post {post_id}...")
        
        url = f"https://i.instagram.com/api/v1/media/{post_id}/comment/"
        
        payload = {
            'comment_text': text,
            '_uid': self.user_id,
            '_uuid': str(uuid.uuid4()),
        }
        
        if parent_comment_id:
            payload['replied_to_comment_id'] = parent_comment_id
        
        try:
            response = self.session.post(url, data=payload, timeout=30)
            
            try:
                result = response.json()
                
                if result.get('status') == 'ok':
                    comment = result.get('comment', {})
                    comment_id = comment.get('pk', 'unknown')
                    
                    print(f"\n[{timestamp}] ✅ SUCCESS!")
                    print(f"[{timestamp}] Comment posted: {text}")
                    print(f"[{timestamp}] Comment ID: {comment_id}")
                    
                    return {'success': True, 'comment_id': comment_id, 'text': text}
                else:
                    error_msg = result.get('message', 'Unknown error')
                    print(f"\n[{timestamp}] ❌ API Error: {error_msg}")
                    return {'success': False, 'error': error_msg}
                    
            except json.JSONDecodeError:
                print(f"\n[{timestamp}] ❌ Invalid JSON response")
                return {'success': False, 'error': 'Invalid JSON response'}
            
        except Exception as e:
            print(f"\n[{timestamp}] ❌ Exception: {e}")
            return {'success': False, 'error': str(e)}

    def get_user_feed(self, user_id: str = None, limit: int = 20) -> Dict:
        """
        Fetch user's recent Threads posts
        """
        target_id = user_id or self.user_id
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"\n[{timestamp}] Fetching feed for user {target_id}...")
        
        # Threads specific timeline endpoint - Trying Candidate 2
        url = f"https://i.instagram.com/api/v1/text_feed/{target_id}/profile/"
        
        try:
            response = self.session.get(url, timeout=30)
            
            # Check for non-200 status codes which might return HTML
            if response.status_code != 200:
                print(f"[{timestamp}] ⚠️ HTTP {response.status_code}")
            
            try:
                result = response.json()
                
                if result.get('status') == 'ok':
                    # Use 'threads' key as discovered
                    threads = result.get('threads', [])
                    
                    posts = []
                    
                    posts = []
                    
                    for thread in threads:
                        # Each thread has 'thread_items', the first one is usually the parent post
                        thread_items = thread.get('thread_items', [])
                        
                        if not thread_items:
                            continue
                            
                        # Get the main post (first item)
                        item = thread_items[0]
                        
                        # Check for 'post' key which is common in Threads
                        post_data = item.get('post', item.get('media', item))
                        
                        # Extract ID and Caption
                        pk = post_data.get('pk') or post_data.get('id')
                        caption = post_data.get('caption', {})
                        text = caption.get('text', '') if caption else ''

                        if pk:
                             created_at = post_data.get('taken_at', 0)
                             posts.append({
                                 'id': pk,
                                 'text': text or '[No text/Media]',
                                 'created_at': created_at,
                                 'code': post_data.get('code', '')
                             })
                    
                    print(f"[{timestamp}] ✅ Found {len(posts)} recent posts")
                    return {'success': True, 'posts': posts[:limit]}
                else:
                    error_msg = result.get('message', 'Unknown error')
                    print(f"[{timestamp}] ❌ API Error: {error_msg}")
                    return {'success': False, 'error': error_msg}

            except json.JSONDecodeError:
                print(f"\n[{timestamp}] ❌ Invalid JSON response from feed endpoint")
                print(f"[DEBUG] Status Code: {response.status_code}")
                print(f"[DEBUG] Response (first 500 chars): {response.text[:500]}")
                return {'success': False, 'error': 'Invalid JSON response (likely HTML error page)'}
                
        except Exception as e:
            print(f"[{timestamp}] ❌ Exception: {e}")
            return {'success': False, 'error': str(e)}

    
    def auto_post(self, messages: List[str], interval: int = 60):
        """Post multiple messages with delays"""
        print(f"\n[+] Auto-posting {len(messages)} messages with {interval}s intervals")
        
        results = []
        for i, msg in enumerate(messages, 1):
            print(f"\n{'='*60}")
            print(f"Post {i}/{len(messages)}")
            print(f"{'='*60}")
            result = self.post(msg)
            results.append(result)
            
            if i < len(messages):
                print(f"\n[+] Waiting {interval}s before next post...")
                time.sleep(interval)
        
        # Summary
        successes = sum(1 for r in results if r.get('success'))
        print(f"\n{'='*60}")
        print(f"SUMMARY: {successes}/{len(messages)} posts successful")
        print(f"{'='*60}")
        
        return results


def main():
    """CLI for direct HTTP bot"""
    import sys
    
    if len(sys.argv) < 2:
        print("""
Direct HTTP Threads Bot v2
===========================

Usage:
    python direct_bot.py "Your post text"
    python direct_bot.py --file messages.txt [interval]
    python direct_bot.py --comments POST_ID
    python direct_bot.py --reply POST_ID "Your reply"
    python direct_bot.py --feed
    python direct_bot.py --test

Examples:
    python direct_bot.py "Hello Threads!"
    python direct_bot.py --file my_posts.txt 120
    python direct_bot.py --comments 3811414973726087851
    python direct_bot.py --reply 3811414973726087851 "Great post!"
    python direct_bot.py --feed
    python direct_bot.py --test
        """)
        return
    
    try:
        bot = DirectThreadsBot()
        
        if sys.argv[1] == '--test':
            # Test post
            result = bot.post("🤖 Test post from direct HTTP bot v2")
            print(f"\n{'='*60}")
            print(f"Final Result: {json.dumps(result, indent=2)}")
            print(f"{'='*60}")
        
        elif sys.argv[1] == '--feed':
            # Fetch user feed
            result = bot.get_user_feed()
            print(f"\n{'='*60}")
            print(f"Final Result: Fetched {len(result.get('posts', []))} posts")
            if result.get('posts'):
                for p in result['posts']:
                    print(f"- {p['id']}: {p['text'][:30]}...")
            print(f"{'='*60}")

        elif sys.argv[1] == '--comments':
            # Fetch comments for a post
            if len(sys.argv) < 3:
                print("Error: Please specify post ID")
                return
            
            post_id = sys.argv[2]
            result = bot.get_comments(post_id)
            print(f"\n{'='*60}")
            print(f"Final Result: Fetched {result.get('count', 0)} comments")
            # Print explicit error if any
            if not result.get('success'):
                print(f"Error: {result.get('error')}")
            print(f"{'='*60}")
        
        elif sys.argv[1] == '--reply':
            # Reply to a post
            if len(sys.argv) < 4:
                print("Error: Usage: --reply POST_ID \"Your reply text\"")
                return
            
            post_id = sys.argv[2]
            reply_text = sys.argv[3]
            result = bot.reply_to_comment(post_id, reply_text)
            print(f"\n{'='*60}")
            print(f"Final Result: {json.dumps(result, indent=2)}")
            print(f"{'='*60}")
        
        elif sys.argv[1] == '--file':
            # Auto-post from file
            if len(sys.argv) < 3:
                print("Error: Please specify file name")
                return
            
            filename = sys.argv[2]
            interval = int(sys.argv[3]) if len(sys.argv) > 3 else 60
            
            with open(filename, 'r', encoding='utf-8') as f:
                messages = [line.strip() for line in f if line.strip()]
            
            bot.auto_post(messages, interval)
        
        else:
            # Single post
            text = ' '.join(sys.argv[1:])  # Join all args as text
            result = bot.post(text)
            print(f"\n{'='*60}")
            print(f"Final Result: {json.dumps(result, indent=2)}")
            print(f"{'='*60}")
    
    except FileNotFoundError as e:
        print(f"\n❌ {e}")
        print("\n[!] Please run 'python threads_app.py' first to authenticate.")
    except KeyboardInterrupt:
        print("\n\n[!] Cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
