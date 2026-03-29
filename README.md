# YouTube Data Weaver

A comprehensive tool for extracting YouTube video data, metadata, captions, and comments using the YouTube Data API v3.

![YouTube Data Weaver](https://img.shields.io/badge/YouTube-Data%20Weaver-red?logo=youtube&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-React-blue?logo=typescript)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green?logo=fastapi)

## ✨ Features

- **Dual Scraping Modes:**
  - 📹 Scrape specific video URLs
  - 📺 Scrape entire channels by date range
  
- **Comprehensive Data Collection:**
  - Video metadata (title, views, likes, duration, etc.)
  - Channel information and subscriber count
  - Top N comments (configurable)
  - Video captions (when available)
  - Thumbnail URLs
  - Calculated metrics (spread rate = views/subscribers)

- **Smart API Key Management:**
  - Support for up to 5 API keys
  - Automatic quota rotation
  - Quota tracking and management
  
- **Multiple Output Formats:**
  - Markdown (.md) files per video
  - CSV summary of all videos
  - OS-safe file naming (Windows + macOS)

- **Robust Error Handling:**
  - Private/deleted video detection
  - Comments disabled handling
  - Unicode filename support
  - Duplicate title resolution

## 🚀 Quick Start (Recommended: One-Click Launch)

You can easily run the application using the provided startup scripts without manually configuring the environments.

### 🪟 Windows
1. Double-click the `start.bat` file in the project folder.
2. The script will automatically set up the required Python environment, install dependencies, and start both the backend and frontend servers.
3. The application will open in your default browser.

### 🍎 Mac / macOS
1. **First Time Setup (Make executable)**:
   - Open your **Terminal** app (search in Spotlight).
   - Type `chmod +x ` (make sure to include the space at the end).
   - Drag and drop the `start.command` file from Finder into the Terminal window.
   - Press **Enter**.
2. **Run**: Now you can simply double-click the `start.command` file in Finder to launch the app!
3. The script will automatically configure everything and open the app in your browser.

---

## 🛠️ Manual Developer Setup

### Prerequisites

- Python 3.10 or higher
- Node.js 18+ and npm
- YouTube Data API v3 keys ([Get them here](#getting-youtube-api-keys))

### Installation

```powershell
# Clone the repository
git clone <YOUR_GIT_URL>
cd youtube-data-weaver-main
```

### Backend Setup

```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate  # Windows PowerShell
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
notepad .env  # Add your API keys

# Run backend server
python main.py
```

Backend will run at: **http://localhost:8000**

### Frontend Setup

```powershell
# Navigate to project root (if in backend folder)
cd ..

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will run at: **http://localhost:5173**

## 🔑 Getting YouTube API Keys

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable **YouTube Data API v3**:
   - Go to **APIs & Services** → **Library**
   - Search for "YouTube Data API v3"
   - Click **Enable**
4. Create credentials:
   - Go to **Credentials** → **Create Credentials** → **API Key**
   - Copy the generated key
5. (Optional) Restrict the key:
   - Click on the key → **API restrictions**
   - Select "YouTube Data API v3"
6. Repeat steps 4-5 to create up to 5 keys for quota rotation

## 📖 Usage

1. **Start both servers** (backend at :8000, frontend at :5173)

2. **Enter API Keys:**
   - Add at least 1 API key (up to 5 for rotation)

3. **Choose Scraping Mode:**
   
   **Mode 1: Video URLs**
   - Paste YouTube video URLs (one per line)
   - Click "Start Scraping"
   
   **Mode 2: Channel + Date Range**
   - Enter channel URL (e.g., `https://www.youtube.com/@channelname`)
   - Select start and end dates
   - Click "Start Scraping"

4. **Configure Options:**
   - Set maximum comments per video (0-1000)
   - Choose output formats (Markdown, CSV, or both)

5. **Monitor Progress:**
   - Real-time progress bar
   - Current video being processed
   - Error list for troubleshooting

6. **Access Results:**
   - Files saved in `output/channel_name/` directory
   - Markdown: `YYYY-MM-DD_video-title.md`
   - CSV: `summary.csv`

## 📁 Output Structure

```
output/
├── channel_name/
│   ├── 2024-01-15_awesome-video.md
│   ├── 2024-01-16_another-video.md
│   ├── 2024-01-17_great-content.md
│   └── summary.csv
└── another_channel/
    ├── 2024-03-10_video-here.md
    └── summary.csv
```

## 📄 Markdown Template

Each video generates a markdown file with this structure:

```markdown
# Video Title

- Video URL: https://www.youtube.com/watch?v=VIDEO_ID
- Channel: Channel Name
- Subscribers: 1,234,567
- Views: 987,654
- Likes: 12,345
- Comment Count: 678
- Duration: 10:25
- Spread Rate: 0.80

---

## Thumbnail
https://i.ytimg.com/vi/VIDEO_ID/maxresdefault.jpg

---

## Captions
Full caption text here... (or "No captions available")

---

## Top Comments
- **User1** (100 likes): Great video!
- **User2** (50 likes): Very informative
```

## ⚙️ Configuration

### Backend (.env)

```env
YOUTUBE_API_KEY_1=your_first_key
YOUTUBE_API_KEY_2=your_second_key
# ... up to 5 keys
DAILY_QUOTA_LIMIT=10000
```

### Frontend (optional)

Create `.env` in project root:

```env
VITE_API_URL=http://localhost:8000
```

## 🔄 Proxy Configuration (Optional)

For high-volume processing (500+ videos/day), configure proxies to avoid rate limiting:

### Setup

1. **Create proxy list file**:
   ```bash
   cp backend/config/proxies.example.txt backend/config/proxies.txt
   ```

2. **Add your proxies** (one per line):
   ```
   http://proxy1.example.com:8080
   http://user:pass@proxy2.example.com:8080
   socks5://proxy3.example.com:1080
   ```

3. **Configure environment variables** in `backend/.env`:
   ```bash
   PROXY_ENABLED=true
   PROXY_FILE=config/proxies.txt
   REQUEST_DELAY=1.0
   PROXY_ROTATION=true
   PROXY_CAPTIONS_ONLY=true
   ```

### Bandwidth Estimates

- **Per video**: ~250 KB average
- **500 videos/day**: ~125 MB/day
- **Monthly usage**: ~3.75 GB/month
- **5GB proxy**: Lasts ~40 days

### Recommendations

- Use **5-10 proxies** for rotation
- Set **REQUEST_DELAY** to 1-2 seconds
- Keep **PROXY_CAPTIONS_ONLY=true** to save bandwidth
- Use residential proxies for best results


## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **httpx** - Async HTTP client for YouTube API
- **yt-dlp** - Caption extraction (text only, no audio)
- **pandas** - CSV generation
- **uvicorn** - ASGI server

### Frontend
- **React** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **shadcn/ui** - UI components
- **Tailwind CSS** - Styling

## 🚨 Limitations & Notes

- **NO audio/video download** - Only metadata and captions
- **NO speech-to-text** - Uses existing captions only
- **API Quota:** 10,000 units/day/key (YouTube default)
- **Rate Limits:** Handled automatically via key rotation
- **Caption Availability:** Not all videos have captions

## 🐛 Troubleshooting

### Backend won't start
```powershell
# Make sure virtual environment is activated
.\venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt

# Check Python version
python --version  # Should be 3.10+
```

### Frontend can't connect to backend
```powershell
# Verify backend is running at :8000
# Check browser console for CORS errors
# Ensure vite.config.ts has proxy configuration
```

### "Quota exceeded" error
- Wait for quota reset (midnight Pacific Time)
- Add more API keys in the UI
- Check [quota usage](https://console.cloud.google.com/apis/api/youtube.googleapis.com/quotas)

### Unicode/Japanese filenames
- Works automatically with unidecode
- Files sanitized to ASCII-safe names
- Original titles preserved in markdown content

## 📊 API Quota Costs

| Operation | Cost (units) |
|-----------|--------------|
| Video metadata | 3 |
| Channel info | 3 |
| Channel videos (per page) | 50 |
| Comments (per page) | 1 |

**Example:** Scraping 100 videos with 100 comments each ≈ 400 units

## 🤝 Contributing

This is a freelance project. For issues or feature requests, contact the project owner.

## 📝 License

Proprietary - All rights reserved

## 🙏 Acknowledgments

- YouTube Data API v3 documentation
- yt-dlp project for caption extraction
- FastAPI and React communities

---

**Built with ❤️ for efficient YouTube data extraction**
