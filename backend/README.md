# Threads Bot - Usage Guide

## 🎉 Working Features

✅ **Post to Threads** - Direct HTTP, actually works!  
✅ **Auto-post from files** - Batch posting with intervals  
✅ **Fetch comments** - Get comments on any post  
✅ **Reply to posts** - Comment on posts  

---

## Quick Start

### 1. Authenticate (First Time Only)

```powershell
python threads_app.py
```

Enter your credentials when prompted. This creates `.threads_session.json`.

### 2. Post a Message

```powershell
python direct_bot.py "Hello Threads!"
```

### 3. Auto-Post from File

```powershell
python direct_bot.py --file example_messages.txt 60
```

Posts all messages with 60-second intervals.

### 4. Fetch Comments

```powershell
python direct_bot.py --comments POST_ID_HERE
```

### 5. Reply to a Post

```powershell
python direct_bot.py --reply POST_ID_HERE "Great content!"
```

---

## Full Command Reference

| Command | Description | Example |
|---------|-------------|---------|
| `python direct_bot.py "text"` | Single post | `python direct_bot.py "Hello!"` |
| `python direct_bot.py --file FILE [interval]` | Auto-post from file | `python direct_bot.py --file posts.txt 120` |
| `python direct_bot.py --comments POST_ID` | Fetch comments | `python direct_bot.py --comments 123456` |
| `python direct_bot.py --reply POST_ID "text"` | Reply to post | `python direct_bot.py --reply 123456 "Nice!"` |
| `python direct_bot.py --test` | Test posting | `python direct_bot.py --test` |

---

## File Structure

**Active Files (Use These):**
- `direct_bot.py` - Main bot script ⭐
- `threads_app.py` - Authentication only
- `.threads_session.json` - Your session (auto-created)
- `example_messages.txt` - Sample messages

**Archived (Ignore These):**
- `old_broken_code/` - Old library-based code (didn't work)

---

## Tips

**Rate Limiting:**
- Use 60-120 second intervals for auto-posting
- Don't exceed ~30 posts per day
- Wait if you get rate limit errors

**Finding Post IDs:**
- Post ID is returned when you create a post
- Look in the "Media ID" field in the output
- Format: `3811414973726087851_77973308053`

**Session Expires:**
- Re-run `python threads_app.py` if session expires
- Typically lasts 24-48 hours

---

## Examples

### Daily Posting Bot

```powershell
# Create daily_quotes.txt with your content
python direct_bot.py --file daily_quotes.txt 180
```

### Engagement Bot

```powershell
# Reply to posts
python direct_bot.py --reply 3811414973726087851 "Love this!"
python direct_bot.py --reply 3811414973726087852 "Great post!"
```

### Check for New Comments

```powershell
# Fetch comments on your latest post
python direct_bot.py --comments YOUR_POST_ID
```

---

## Troubleshooting

**"Session file not found"**
→ Run `python threads_app.py` first

**"Media is unavailable"**
→ Wait 30-60 seconds for post to process, then try again

**Rate limit errors**
→ Wait 1-2 hours, increase intervals

**"CSRF token" errors**
→ Delete `.threads_session.json` and re-authenticate

---

## Success! 🎉

You now have a working Threads bot that:
- ✅ Actually posts (no more CSRF errors!)
- ✅ Auto-posts from files
- ✅ Fetches comments
- ✅ Replies to posts
- ✅ Simple CLI interface

Enjoy your automated Threads posting!
