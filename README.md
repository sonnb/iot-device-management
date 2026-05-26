# 🚀 Tkinter WebSocket + HTTP Client

A lightweight Python 3 desktop client built with `tkinter` for testing
and interacting with servers via **WebSocket** and **HTTP**.

This tool is designed for developers who need a simple UI to send
JSON-based commands, debug APIs, and monitor responses in real time.

------------------------------------------------------------------------

## ✨ Features

-   🧰 **User-friendly GUI (Tkinter)**
-   ⚡ **WebSocket support**
    -   Connect / Disconnect
    -   Send JSON messages
    -   Real-time response logging
    -   Automatic handshake after a successful connection
-   🧩 **Default commands**
    -   Ping, Login, Handshake, Subscribe, Echo
-   🚀 **HTTP support**

## 🧾 Requirements

-   Python **3.10+**
-   tkinter (included with Python, Linux may need python3-tk)

------------------------------------------------------------------------

## 🧪 Installation

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

------------------------------------------------------------------------

## ▶️ Run

```bash
python main.py
```

------------------------------------------------------------------------

## 🧭 Usage

### WebSocket

-   Enter URL: ws://localhost:8765/ws
-   Click Connect → Send → Disconnect

Example:

```json
{
  "action": "ping",
  "timestamp": "2026-03-27T12:00:00Z"
}
```

### Handshake

A default handshake command is available in the command list.
It is sent automatically after the WebSocket connects and will also
appear in the UI for manual testing.

Example:

```json
{
  "action": "handshake",
  "clientId": "demo-client",
  "token": "replace-me",
  "capabilities": {
    "deviceType": "sensor",
    "firmwareVersion": "1.0.0"
  }
}
```

Note: The UI includes an "Auto-send handshake" toggle in the Server configuration section. When enabled, the client will automatically send the handshake after connecting. The client also validates handshake payloads and requires the top-level field `action: "handshake"`.

### HTTP

```json
{
  "method": "POST",
  "path": "/api/commands",
  "headers": {"Content-Type": "application/json"},
  "body": {"action": "status"},
  "timeout": 10
}
```

------------------------------------------------------------------------

## 🧱 Tech Stack

-   Python
-   Tkinter
-   requests
-   websocket-client

------------------------------------------------------------------------

## 📄 License

Free to use and modify.
