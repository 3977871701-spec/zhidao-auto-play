# Token Usage Dashboard

Real-time token usage monitoring web dashboard with mobile-first responsive design.

## Features

- 📊 **Real-time stats**: Session tokens, daily tokens, per-model breakdown
- 📈 **Live history chart**: Last 20 requests visualized
- 🌙 **Dark/Light mode**: Toggle via top-right button
- 📱 **Mobile-first**: Touch-friendly, responsive layout
- 🔄 **Auto-refresh**: Updates every 5 seconds
- 🔒 **API key display**: Masked key shown in card
- 🌐 **Network accessible**: Open from any device on local Wi-Fi

## Quick Start

### 1. Install dependencies

```bash
pip install flask
```

### 2. Run the server

```bash
cd D:\zhidao-auto-play\token-dashboard
python app.py
```

You'll see output like:
```
==================================================
  Token Usage Dashboard
  Local:   http://localhost:5000
  Network: http://192.168.x.x:5000
  (Press Ctrl+C to stop)
==================================================
```

### 3. Open in browser

- **From this PC**: http://localhost:5000
- **From phone/tablet**: http://192.168.x.x:5000 (your PC's local IP)

## Injecting Token Data

External tools can push token usage to the dashboard via the `/api/inject` endpoint.

### cURL example:
```bash
curl -X POST http://localhost:5000/api/inject ^
  -H "Content-Type: application/json" ^
  -d "{\"tokens\": 1500, \"model\": \"MiniMax-M2\", \"prompt_tokens\": 1200, \"completion_tokens\": 300}"
```

### Python example:
```python
import requests
requests.post("http://localhost:5000/api/inject", json={
    "tokens": 1500,
    "model": "MiniMax-M2",
    "prompt_tokens": 1200,
    "completion_tokens": 300
})
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Dashboard UI |
| GET | `/api/status` | Current token stats |
| GET | `/api/history` | Historical usage data |
| POST | `/api/inject` | Push token usage data |
| POST | `/api/reset` | Reset session counter |
| POST | `/api/config/apikey` | Update API key display |

## Updating API Key

The dashboard shows a masked API key. To update it:

```python
import requests
requests.post("http://localhost:5000/api/config/apikey", json={
    "api_key": "your-actual-api-key-here"
})
```

## Theme

Dark mode is default. Click the 🌙/☀️ button to toggle.

## Tech Stack

- **Backend**: Python Flask (single file, no dependencies except Flask)
- **Frontend**: Vanilla HTML/CSS/JS, no external libraries
- **Charts**: Pure SVG (no Chart.js dependency)
- **Storage**: Local JSON file (`token_data.json`) for persistence across restarts

## Troubleshooting

**Cannot access from phone?**
- Make sure your firewall allows port 5000
- On Windows: Run as administrator or disable firewall for the app
- Check you're on the same Wi-Fi network

**Data not updating?**
- Verify `app.py` is still running (check the terminal window)
- Click the "Refresh" button to force update

**Reset not working?**
- Run from an elevated terminal if permissions are an issue
