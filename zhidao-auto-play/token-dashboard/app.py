"""
Token Usage Monitoring Dashboard - Flask Backend
Reads real token usage from OpenClaw session JSONL files.
Run on 0.0.0.0:5000 to allow local network access.
"""

from flask import Flask, jsonify, render_template
import json
import os
from datetime import datetime, date
from threading import Lock
import time

app = Flask(__name__, template_folder=".", static_folder="static")
app.config["JSON_AS_ASCII"] = False

# Import token tracker
from token_tracker import extract_sessions_data, get_current_session_data, get_local_today

DATA_DIR = os.path.dirname(os.path.abspath(__file__)) or "."

# Thread-safe cached data
data_lock = Lock()
_cached_data = {}
_cache_time = 0
CACHE_TTL = 10  # seconds - auto-refresh from session files every 10s


def get_data():
    """Get token data, using cache if still fresh."""
    global _cached_data, _cache_time
    now = time.time()
    if not _cached_data or (now - _cache_time) > CACHE_TTL:
        with data_lock:
            _cached_data = extract_sessions_data()
            _cache_time = now
    return _cached_data


def get_cached_data():
    """Get cached data without refresh."""
    global _cached_data
    return _cached_data


@app.route("/")
def index():
    """Serve the main dashboard HTML."""
    return render_template("index.html")


@app.route("/api/status")
def get_status():
    """Return current token usage statistics from real session data."""
    data = get_data()
    today_date = get_local_today()

    # Get current session data (most recent session only = current browser session)
    curr = get_current_session_data()

    # Build models dict for display (compatible with frontend)
    models_display = {}
    all_models = data.get("models", {})
    total_model_tokens = sum(m["tokens"] for m in all_models.values()) or 1

    # Map to frontend's expected model keys
    key_map = {
        "MiniMax-M2": "MiniMax-M2",
        "GPT-4": "GPT-4",
        "Claude-3": "Claude-3",
        "DeepSeek": "Other",
        "Gemini": "Other",
        "Qwen": "Other",
        "Other": "Other",
    }
    for model_key in ["MiniMax-M2", "GPT-4", "Claude-3", "Other"]:
        models_display[model_key] = {"tokens": 0, "requests": 0}

    for mkey, mdata in all_models.items():
        display_key = key_map.get(mkey, "Other")
        models_display[display_key]["tokens"] += mdata["tokens"]
        models_display[display_key]["requests"] += mdata["requests"]

    return jsonify({
        "session_tokens": curr.get("session_tokens", 0),
        "session_requests": curr.get("requests", 0),
        "session_model": curr.get("model", "Unknown"),
        "today_tokens": data.get("today_tokens", 0),
        "total_tokens": data.get("total_tokens", 0),
        "api_key": "sk-****-****-****-f3a2",
        "models": models_display,
        "last_update": datetime.now().strftime("%H:%M:%S"),
        "uptime": get_uptime(),
        "local_today": today_date,
        "file_count": data.get("file_count", 0),
        "session_count": data.get("session_count", 0),
    })


@app.route("/api/history")
def get_history():
    """Return historical usage data for charts."""
    data = get_data()
    history = data.get("history", [])
    return jsonify(history)


@app.route("/api/sessions")
def get_sessions():
    """Return per-session token breakdown."""
    data = get_data()
    sessions = data.get("sessions", [])
    return jsonify({
        "sessions": sessions,
        "count": len(sessions),
    })


@app.route("/api/models")
def get_models():
    """Return detailed per-model stats."""
    data = get_data()
    return jsonify(data.get("models", {}))


@app.route("/api/inject", methods=["POST"])
def inject_token():
    """
    Inject token usage data (called by external tools/systems).
    This is a no-op for real tracker mode - data comes from session files.
    Kept for backward compatibility.
    """
    from flask import request
    payload = request.get_json() or {}
    tokens = payload.get("tokens", 0)
    if tokens > 0:
        # Force cache refresh
        global _cache_time
        _cache_time = 0
    return jsonify({"status": "ok", "note": "real data from session files"})


@app.route("/api/config", methods=["GET"])
def get_config():
    """Return current configuration."""
    return jsonify({
        "api_key": "sk-****-****-****-f3a2",
        "refresh_interval": 10,
        "server_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mode": "session_files",
        "sessions_dir": r"C:\Users\Administrator\.openclaw\agents\main\sessions",
    })


@app.route("/api/config/apikey", methods=["POST"])
def set_apikey():
    """API key setting is not applicable in real-tracker mode."""
    from flask import request
    return jsonify({"status": "ok", "note": "API key not applicable in session-file mode"})


@app.route("/api/reset", methods=["POST"])
def reset_session():
    """Reset is a no-op in real tracker mode - data comes from immutable session files."""
    return jsonify({"status": "ok", "note": "reset not applicable - data from session files"})


# Simple uptime tracking
import time as time_module
_start_time = time_module.time()


def get_uptime():
    """Return server uptime as string."""
    elapsed = int(time_module.time() - _start_time)
    h, remainder = divmod(elapsed, 3600)
    m, s = divmod(remainder, 60)
    return f"{h}h {m}m {s}s"


if __name__ == "__main__":
    # Warm up cache
    print("Loading session data...")
    _cached_data = extract_sessions_data()
    _cache_time = time.time()
    print(f"Loaded {_cached_data.get('file_count', 0)} session files")
    print(f"Total tokens: {_cached_data.get('total_tokens', 0):,}")
    print(f"Today tokens:  {_cached_data.get('today_tokens', 0):,}")

    # Detect local IP for network access
    import socket
    local_ip = "0.0.0.0"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        pass

    print(f"\n{'='*50}")
    print(f"  Token Usage Dashboard (Real Session Data)")
    print(f"  Local:   http://localhost:5000")
    print(f"  Network: http://{local_ip}:5000")
    print(f"  Auto-refresh: every {CACHE_TTL} seconds")
    print(f"  (Press Ctrl+C to stop)")
    print(f"{'='*50}\n")

    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
