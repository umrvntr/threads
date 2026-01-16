import os
import sys

def ssl_monkeypatch():
    """Nuclear bypass for Windows Store SSL errors (Serbian gov cert issue)."""
    import ssl
    import certifi
    import os
    
    # 1. Force environment variables for libraries like 'requests'
    os.environ['REQUESTS_CA_BUNDLE'] = certifi.where()
    os.environ['SSL_CERT_FILE'] = certifi.where()
    
    # 2. Patch SSLContext.load_default_certs to use certifi instead of Windows Store
    def patched_load_default_certs(self, purpose=ssl.Purpose.SERVER_AUTH):
        self.load_verify_locations(cafile=certifi.where())
    
    ssl.SSLContext.load_default_certs = patched_load_default_certs

    # 3. Disable the specific internal method that crashes on Windows
    if hasattr(ssl.SSLContext, '_load_windows_store_certs'):
        ssl.SSLContext._load_windows_store_certs = lambda self, storename, purpose: None

    # 4. Patch create_default_context for aiohttp
    def patched_create_default_context(*args, **kwargs):
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.load_verify_locations(cafile=certifi.where())
        return context

    ssl.create_default_context = patched_create_default_context

# APPLY PATCH IMMEDIATELY before importing any libs that use ssl/aiohttp
ssl_monkeypatch()

import json
import asyncio
import getpass
from threads_api.src.threads_api import ThreadsAPI
from threads_api.src.http_sessions.aiohttp_session import AioHTTPSession
from instagrapi import Client
from yarl import URL

# Standardized Pixel 7 Pro UA
INSTA_UA = "Mozilla/5.0 (Linux; Android 14; Pixel 7 Pro; Build/UKQ1.230917.001.C2; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/120.0.0.0 Mobile Safari/537.36 Instagram 313.0.0.33.376 Android (34/14; 440dpi; 1080x2262; Google; Pixel 7 Pro; cheetah; arm64-v8a; en_US; 550756070)"

async def main():
    ssl_monkeypatch()
    print("=== Threads Interactive App ===")
    
    # 1. Get Credentials
    username = input("Enter Threads Username: ").strip()
    password = getpass.getpass("Enter Threads Password: ").strip()
    
    if not username or not password:
        print("Error: Username and password are required.")
        return

    # 2. Authenticate with instagrapi
    cl = Client()
    
    # Check for existing session
    session_file = ".threads_session.json"
    session_loaded = False
    if os.path.exists(session_file):
        try:
            with open(session_file, "r") as f:
                saved_data = json.load(f)
            if saved_data.get("username") == username:
                use_saved = input(f"\n[?] Found saved session for {username}. Use it? (Y/n): ").strip().lower()
                if use_saved in ['', 'y', 'yes']:
                    print("[+] Loading saved session...")
                    cl.set_settings(saved_data["settings"])
                    # Re-verify user_id and token from saved data to ensure consistency
                    cl.user_id = saved_data["user_id"]
                    # We assume cookies are valid. Passing True means we trust the session.
                    login_success = True 
                    session_loaded = True
                    print(f"[+] Loaded session for ID: {cl.user_id}")
        except Exception as e:
            print(f"[-] Failed to load session: {e}")

    if not session_loaded:
        print(f"\n[+] Authenticating as {username}...")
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
        
        try:
            login_success = cl.login(username, password)
            if not login_success:
                print("[-] Login failed.")
                return
        except Exception as e:
            print(f"[-] Login error: {e}")
            return
    
    user_id = cl.user_id
    if not session_loaded:
        print(f"[+] Login successful! User ID: {user_id}")

    # 3. Initialize ThreadsAPI and Synchronize
    print("[+] Initializing ThreadsAPI...")
    # Skip library's auto-load of settings_path to avoid collision crashes
    api = ThreadsAPI(settings_path=None)
    
    # Ensure sessions are started
    await api._auth_session.start()
    await api._public_session.start()
    
    # Extract cookies and sync to api's internal session
    print("\n--- COOKIE HUNTER ---")
    print(f"cl.private.cookies keys: {list(cl.private.cookies.keys())}")
    print(f"cl.public.cookies keys: {list(cl.public.cookies.keys())}")
    
    # Merge cookies manually since get_cookies() might be missing
    cookie_dict = {}
    cookie_dict.update(cl.public.cookies)
    cookie_dict.update(cl.private.cookies)
    
    csrftoken = cookie_dict.get('csrftoken', '')
    print(f"Hunter and Merger found CSRFToken: {csrftoken[:5] if csrftoken else 'NOT FOUND'}")
    print("---------------------\n")

    # Attempt to extract token from fresh login if available
    token = None
    try:
        auth_header = cl.private.headers.get('Authorization', '')
        if "Bearer IGT:2:" in auth_header:
            token = auth_header.split("Bearer IGT:2:")[-1]
    except Exception:
        pass
    
    # COOKIE & TOKEN RECOVERY
    # Save session for backend
    # IMPORTANT: We must manually inject the full cookie jar into settings because 
    # instagrapi might not have sync'd everything to its internal dict yet.
    settings = cl.get_settings()
    settings['cookies'] = cookie_dict # Force-save the working cookies
    
    session_data = {
        "username": username,
        "token": token,
        "user_id": user_id,
        "settings": settings
    }
    with open(".threads_session.json", "w") as f:
        json.dump(session_data, f)
    print("[+] Session saved to .threads_session.json")

    # This triggers the patched set_logged_in_state which now handles CSRF
    await api.set_logged_in_state(username=username, token=token, csrftoken=csrftoken)
    
    print("\n" + "="*30)
    print("      THREADS SESSION ACTIVE")
    print("="*30)
    print("The backend can now use this session.")
    print("\nMenu:")
    print("1. Create Post")
    print("2. Fetch Comments for Post ID")
    print("3. Reply to Post")
    print("q. Quit (Session remains active in .session.json)")
    
    while True:
        choice = input("\nChoice: ").strip().lower()
        if choice == '1':
            text = input("Enter post text: ")
            try:
                # API uses post(caption=...)
                result = await api.post(caption=text)
                print(f"[+] Published! ID: {result}")
            except Exception as e:
                print(f"[-] Publish error: {e}")
        elif choice == '2':
            post_id = input("Enter Post ID: ")
            try:
                # get_post returns the thread structure including replies
                thread = await api.get_post(post_id)
                print(f"[+] Found {len(thread.containing_thread.thread_items) if thread and thread.containing_thread else 0} thread items.")
                
                # Check replies
                if thread.reply_threads:
                     print(f"[+] Found {len(thread.reply_threads)} direct replies.")
                     for reply_thread in thread.reply_threads[:5]:
                         if reply_thread.thread_items:
                             item = reply_thread.thread_items[0]
                             username = item.post.user.username if item.post and item.post.user else "Unknown"
                             text = item.post.caption.text if item.post and item.post.caption else "No text"
                             print(f"  - {username}: {text}")
            except Exception as e:
                print(f"[-] Fetch error: {e}")
        elif choice == '3':
            post_id = input("Enter Post ID: ")
            text = input("Enter reply text: ")
            try:
                # Reply is just a post with parent_post_id
                result = await api.post(caption=text, parent_post_id=post_id)
                print(f"[+] Replied! Result: {result}")
            except Exception as e:
                print(f"[-] Reply error: {e}")
        elif choice == 'q':
            break

    await api.close_gracefully()
    print("Goodbye!")

if __name__ == "__main__":
    asyncio.run(main())
