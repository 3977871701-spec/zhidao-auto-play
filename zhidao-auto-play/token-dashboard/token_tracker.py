"""
Token Tracker - Scans OpenClaw session JSONL files and extracts real token usage.
"""

import json
import os
from datetime import datetime, date, timezone, timedelta
from pathlib import Path
from collections import defaultdict

SESSIONS_DIR = r"C:\Users\Administrator\.openclaw\agents\main\sessions"

# Shanghai timezone (UTC+8) for local date comparison
SHANGHAI_TZ = timezone(timedelta(hours=8))


def utc_ts_to_local_date(ts_val):
    """
    Convert a UTC ISO timestamp string or epoch ms to local date string (YYYY-MM-DD).
    Handles both:
      - '2026-04-17T21:02:19.200Z' (ISO string with Z suffix)
      - 1776459739200 (epoch milliseconds)
    Returns: 'YYYY-MM-DD' string in local time.
    """
    if isinstance(ts_val, str):
        # Strip Z and parse as UTC
        s = ts_val.replace("Z", "+00:00")
        try:
            dt_utc = datetime.fromisoformat(s)
        except ValueError:
            # Fallback: try with microseconds
            s = ts_val.rstrip("Z").rstrip("+00:00")
            dt_utc = datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")
        # Convert to Shanghai local
        return dt_utc.astimezone(SHANGHAI_TZ).strftime("%Y-%m-%d")
    elif isinstance(ts_val, (int, float)):
        # Epoch milliseconds -> UTC datetime -> Shanghai local date
        dt_utc = datetime.utcfromtimestamp(ts_val / 1000)
        return dt_utc.strftime("%Y-%m-%d")
    return ""


def get_local_today():
    """Return today's date string in Shanghai timezone."""
    return datetime.now(SHANGHAI_TZ).strftime("%Y-%m-%d")


TODAY_DATE = get_local_today()


def get_all_session_files():
    """Return list of active session .jsonl files (not .reset, .lock, .deleted, .checkpoint)."""
    sessions_path = Path(SESSIONS_DIR)
    if not sessions_path.exists():
        return []

    files = []
    for f in sessions_path.iterdir():
        if f.suffix == ".jsonl" and not any(x in f.name for x in [".reset", ".lock", ".deleted", ".checkpoint"]):
            files.append(f)
    return sorted(files, key=lambda f: f.stat().st_mtime, reverse=True)


def extract_sessions_data():
    """
    Read all session files and extract token usage.
    Returns a dict with computed stats.
    """
    session_files = get_all_session_files()

    # Accumulators
    total_input = 0
    total_output = 0
    total_cache_read = 0
    total_cache_write = 0
    total_all = 0

    today_input = 0
    today_output = 0
    today_cache_read = 0
    today_cache_write = 0
    today_all = 0

    models = defaultdict(lambda: {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0, "totalTokens": 0, "requests": 0})
    sessions = {}  # session_id -> {...}

    # History entries (for chart)
    history = []

    for session_file in session_files:
        session_id = session_file.stem
        sessions[session_id] = {
            "sessionId": session_id,
            "file": session_file.name,
            "date": "",
            "totalTokens": 0,
            "requests": 0,
            "input": 0,
            "output": 0,
            "cacheRead": 0,
            "cacheWrite": 0,
            "model": None,
        }

        try:
            with open(session_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        record = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    # Handle both direct message format and wrapped format
                    msg = None
                    if record.get("type") == "message" and "message" in record:
                        msg = record["message"]
                    elif "role" in record:
                        msg = record

                    if not msg:
                        continue

                    # Extract usage
                    usage = msg.get("usage")
                    if not usage or not isinstance(usage, dict):
                        continue

                    input_tok = usage.get("input", 0)
                    output_tok = usage.get("output", 0)
                    cache_read = usage.get("cacheRead", 0)
                    cache_write = usage.get("cacheWrite", 0)
                    total_tok = usage.get("totalTokens", input_tok + output_tok)

                    if total_tok == 0 and input_tok == 0 and output_tok == 0:
                        continue

                    # Extract provider/model
                    model = msg.get("model", "Unknown")
                    provider = msg.get("provider", "unknown")

                    # Normalize model key for display
                    model_key = normalize_model_key(model, provider)

                    # Extract timestamp to get local date
                    # Try record-level timestamp first, then message-level
                    ts_source = record.get("timestamp") or (msg.get("timestamp"))
                    msg_date = utc_ts_to_local_date(ts_source) if ts_source else ""

                    # Accumulate totals
                    total_input += input_tok
                    total_output += output_tok
                    total_cache_read += cache_read
                    total_cache_write += cache_write
                    total_all += total_tok

                    # Check if today's message (local date)
                    is_today = msg_date == TODAY_DATE

                    if is_today:
                        today_input += input_tok
                        today_output += output_tok
                        today_cache_read += cache_read
                        today_cache_write += cache_write
                        today_all += total_tok

                    # Per-model stats
                    m = models[model_key]
                    m["input"] += input_tok
                    m["output"] += output_tok
                    m["cacheRead"] += cache_read
                    m["cacheWrite"] += cache_write
                    m["totalTokens"] += total_tok
                    m["requests"] += 1

                    # Per-session stats
                    sess = sessions[session_id]
                    sess["totalTokens"] += total_tok
                    sess["requests"] += 1
                    sess["input"] += input_tok
                    sess["output"] += output_tok
                    sess["cacheRead"] += cache_read
                    sess["cacheWrite"] += cache_write
                    if sess["model"] is None:
                        sess["model"] = model_key
                    if sess["date"] == "" and msg_date:
                        sess["date"] = msg_date

                    # History entry (per API call)
                    if ts_source:
                        entry_ts = ts_source
                        time_str = ""
                        date_str = msg_date or TODAY_DATE
                        try:
                            if isinstance(entry_ts, str):
                                dt_parsed = datetime.fromisoformat(entry_ts.replace("Z", "+00:00")).astimezone(SHANGHAI_TZ)
                            else:
                                dt_parsed = datetime.utcfromtimestamp(entry_ts / 1000).astimezone(SHANGHAI_TZ)
                            time_str = dt_parsed.strftime("%H:%M:%S")
                            date_str = dt_parsed.strftime("%Y-%m-%d")
                        except Exception:
                            time_str = "--:--:--"

                        history.append({
                            "time": time_str,
                            "date": date_str,
                            "tokens": total_tok,
                            "input": input_tok,
                            "output": output_tok,
                            "model": model_key,
                            "sessionId": session_id,
                            "cacheRead": cache_read,
                        })

        except Exception as e:
            print(f"Error reading {session_file}: {e}")
            continue

    # Build model dict with normalized keys
    models_dict = {}
    for key, m in models.items():
        models_dict[key] = {
            "tokens": m["totalTokens"],
            "input": m["input"],
            "output": m["output"],
            "cacheRead": m["cacheRead"],
            "cacheWrite": m["cacheWrite"],
            "requests": m["requests"],
        }

    # Session summary
    session_list = []
    for sid, sess in sessions.items():
        if sess["requests"] > 0:
            session_list.append(sess)

    # Sort history by timestamp (oldest first for chart)
    history.sort(key=lambda h: h.get("date", "") + " " + h.get("time", ""))

    return {
        "total_input": total_input,
        "total_output": total_output,
        "total_cache_read": total_cache_read,
        "total_cache_write": total_cache_write,
        "total_tokens": total_all,
        "today_input": today_input,
        "today_output": today_output,
        "today_cache_read": today_cache_read,
        "today_cache_write": today_cache_write,
        "today_tokens": today_all,
        "models": models_dict,
        "sessions": session_list,
        "history": history[-100:],  # Last 100 entries
        "session_count": len(session_list),
        "file_count": len(session_files),
        "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "local_today": TODAY_DATE,
    }


def normalize_model_key(model: str, provider: str) -> str:
    """Normalize model name to a display key."""
    m_lower = (model or "").lower()
    p_lower = (provider or "").lower()

    if "mini" in m_lower or "m2" in m_lower:
        return "MiniMax-M2"
    elif "gpt-4" in m_lower or "gpt4" in m_lower or "o1" in m_lower or "o3" in m_lower or "o4" in m_lower:
        return "GPT-4"
    elif "claude" in m_lower:
        return "Claude-3"
    elif "gemini" in m_lower:
        return "Gemini"
    elif "deepseek" in m_lower:
        return "DeepSeek"
    elif "qwen" in m_lower:
        return "Qwen"
    elif p_lower == "minimax":
        return "MiniMax-M2"
    elif p_lower == "openai":
        return "GPT-4"
    elif p_lower == "anthropic":
        return "Claude-3"
    else:
        return "Other"


def get_current_session_data():
    """Get only the most recent (active) session's data for session token count."""
    files = get_all_session_files()
    if not files:
        return {"session_tokens": 0, "requests": 0}

    # The first (most recent) file is the current/active session
    current_file = files[0]

    total_tokens = 0
    requests = 0
    model = None

    try:
        with open(current_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue

                msg = None
                if record.get("type") == "message" and "message" in record:
                    msg = record["message"]
                elif "role" in record:
                    msg = record

                if not msg:
                    continue

                usage = msg.get("usage")
                if not usage:
                    continue

                total_tok = usage.get("totalTokens", usage.get("input", 0) + usage.get("output", 0))
                if total_tok == 0 and usage.get("input", 0) == 0 and usage.get("output", 0) == 0:
                    continue

                total_tokens += total_tok
                requests += 1

                if model is None:
                    model = normalize_model_key(msg.get("model", ""), msg.get("provider", ""))

    except Exception:
        pass

    return {
        "session_tokens": total_tokens,
        "requests": requests,
        "model": model or "Unknown",
        "session_file": current_file.name,
    }


if __name__ == "__main__":
    data = extract_sessions_data()
    print(f"Today ({data['local_today']}): {data['today_tokens']:,} tokens")
    print(f"Total tokens: {data['total_tokens']:,}")
    print(f"Session count: {data['session_count']}")
    print(f"File count: {data['file_count']}")
    print("Models:", {k: v["tokens"] for k, v in data["models"].items()})
    print("Last updated:", data["last_updated"])
