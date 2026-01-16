# 🧵 Threads Bot - Autoposter & Autocommenter

Full-featured Threads bot with web UI. Just add your credentials and go!

## ⚡ Quick Start

1. **Clone & Setup**
```bash
git clone <repo>
cd threads-bot

# On Windows (PowerShell):
.\setup.ps1

# If you have 'make' installed:
make setup
```

2. **Add Credentials**
Edit `backend/.env` (use `.env.example` as template):
```env
THREADS_USERNAME=kaylamilkowsky888
THREADS_PASSWORD=your_password_here
THREADS_MOCK_MODE=True
```

3. **Start**
```bash
# On Windows:
.\start.ps1

# With make:
make start
```

4. **Open UI**
http://localhost:9999

## 🎯 Features

- ✅ **Create posts** via sleek web UI
- ✅ **Auto-comment** on specific threads
- ✅ **Rate limiting** built-in to prevent bans
- ✅ **Content validation** (char limits & spam protection)
- ✅ **Health monitoring** with real-time status
- ✅ **Full error handling** with system logs

## 📡 API Endpoints

- `GET  /api/health`    - System health & mode
- `POST /api/posts`     - Create thread post
- `POST /api/comments`  - Create comment on thread

## 🛠 Commands

```bash
make setup    # Install dependencies
make start    # Start backend & frontend
make stop     # Stop services
make test     # Run all tests
make clean    # Remove caches
```

## 🔒 Security

- ✅ Credentials in `.env` (never committed)
- ✅ Rate limiting prevents bans
- ✅ Content validation blocks potentially harmful spam
- ✅ Pydantic-powered configuration management

## 📝 License

MIT
