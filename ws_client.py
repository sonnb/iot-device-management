import json
import threading
from typing import Callable, Optional

from websocket import WebSocketApp


class WebSocketManager:
    def __init__(
        self,
        logger,
        on_message: Optional[Callable[[str], None]] = None,
        on_status_change: Optional[Callable[[bool], None]] = None,
        handshake_payload: Optional[dict] = None,
    ) -> None:
        self.logger = logger
        self.on_message = on_message
        self.on_status_change = on_status_change
        self.ws_app = None
        self.ws_thread = None
        self.connected = False
        self.handshake_payload = handshake_payload
        self.handshake_sent = False
        self.handshake_acknowledged = False
        self.auto_send_handshake = True

    def connect(self, ws_url: str) -> None:
        if self.connected:
            self.logger.log("WebSocket is already connected.")
            return

        if not ws_url:
            self.logger.log("WebSocket URL is empty.")
            return

        self.logger.log(f"Connecting to WebSocket: {ws_url}")

        def run_ws() -> None:
            self.ws_app = WebSocketApp(
                ws_url,
                on_open=self._on_open,
                on_message=self._on_message,
                on_error=self._on_error,
                on_close=self._on_close,
            )
            try:
                self.ws_app.run_forever()
            except Exception as exc:
                self.logger.log(f"WebSocket run_forever exception: {exc}")

        self.ws_thread = threading.Thread(target=run_ws, daemon=True)
        self.ws_thread.start()

    def disconnect(self) -> None:
        if self.ws_app is None:
            self.logger.log("No active WebSocket connection.")
            return

        self.logger.log("Disconnecting WebSocket...")
        try:
            self.ws_app.close()
        except Exception as exc:
            self.logger.log(f"Disconnect error: {exc}")

    def send_json(self, payload: dict) -> None:
        if not self.connected or self.ws_app is None:
            self.logger.log("Cannot send via WebSocket: not connected.")
            return

        if not self.validate_payload(payload):
            return

        try:
            raw_payload = json.dumps(payload)
            self.ws_app.send(raw_payload)
            self.logger.log(f"Sent WebSocket message: {raw_payload}")
        except Exception as exc:
            self.logger.log(f"WebSocket send error: {exc}")

    def send_handshake(self) -> None:
        if not self.connected or self.ws_app is None:
            self.logger.log("Cannot send handshake: not connected.")
            return

        if self.handshake_sent:
            self.logger.log("Handshake already sent for this connection.")
            return

        if not self.handshake_payload:
            self.logger.log("Handshake payload is not configured.")
            return

        if not self.validate_payload(self.handshake_payload, require_action="handshake"):
            return

        try:
            raw_payload = json.dumps(self.handshake_payload)
            self.ws_app.send(raw_payload)
            self.handshake_sent = True
            self.logger.log(f"Sent WebSocket handshake: {raw_payload}")
        except Exception as exc:
            self.logger.log(f"WebSocket handshake send error: {exc}")

    def set_handshake_payload(self, payload: dict) -> None:
        self.handshake_payload = payload
        self.handshake_sent = False

    def validate_payload(self, payload: dict, require_action: Optional[str] = None) -> bool:
        if not isinstance(payload, dict):
            self.logger.log("Invalid payload: expected JSON object.")
            return False

        if not payload:
            self.logger.log("Invalid payload: payload is empty.")
            return False

        action = payload.get("action")
        if not action or not isinstance(action, str):
            self.logger.log("Invalid payload: missing or invalid 'action' field.")
            return False

        if require_action and action != require_action:
            self.logger.log(f"Invalid payload: expected action '{require_action}' but got '{action}'.")
            return False

        return True

    def _set_connected(self, value: bool) -> None:
        self.connected = value
        if not value:
            self.handshake_sent = False
            self.handshake_acknowledged = False

        if self.on_status_change:
            self.on_status_change(value)

    def _on_open(self, _ws) -> None:
        self._set_connected(True)
        self.logger.log("WebSocket connected.")
        if self.auto_send_handshake and self.handshake_payload:
            self.send_handshake()

    def _on_message(self, _ws, message: str) -> None:
        # Attempt to detect handshake acknowledgement messages before delegating
        try:
            payload = json.loads(message)
            if isinstance(payload, dict):
                action = payload.get("action")
                if action == "handshake_ack":
                    self.handshake_acknowledged = True
                    self.logger.log("Handshake acknowledged by server.")
        except Exception:
            # Non-JSON or other parse error — ignore for handshake handling
            pass

        if self.on_message:
            self.on_message(message)
            return

        self.logger.log(f"WebSocket received: {message}")

    def _on_error(self, _ws, error) -> None:
        self.logger.log(f"WebSocket error: {error}")

    def _on_close(self, _ws, close_status_code, close_msg) -> None:
        self._set_connected(False)
        self.logger.log(f"WebSocket closed. code={close_status_code}, message={close_msg}")
