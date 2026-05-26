import json
import unittest

from ws_client import WebSocketManager


class StubLogger:
    def __init__(self):
        self.messages = []

    def log(self, message: str) -> None:
        self.messages.append(message)


class StubWebSocketApp:
    def __init__(self):
        self.sent = []

    def send(self, data: str) -> None:
        self.sent.append(data)

    def close(self) -> None:
        pass


class WebSocketManagerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.logger = StubLogger()
        self.manager = WebSocketManager(logger=self.logger)
        self.manager.ws_app = StubWebSocketApp()

    def test_validate_payload_rejects_non_dict(self) -> None:
        result = self.manager.validate_payload("not-a-dict")
        self.assertFalse(result)
        self.assertTrue(any("expected JSON object" in msg for msg in self.logger.messages))

    def test_validate_payload_rejects_missing_action(self) -> None:
        result = self.manager.validate_payload({"key": "value"})
        self.assertFalse(result)
        self.assertTrue(any("missing or invalid 'action' field" in msg for msg in self.logger.messages))

    def test_send_handshake_sends_payload_when_connected(self) -> None:
        self.manager.connected = True
        self.manager.handshake_payload = {
            "action": "handshake",
            "clientId": "test-client",
            "token": "secret",
        }

        self.manager.send_handshake()

        self.assertTrue(self.manager.handshake_sent)
        self.assertEqual(len(self.manager.ws_app.sent), 1)
        sent_payload = json.loads(self.manager.ws_app.sent[0])
        self.assertEqual(sent_payload["action"], "handshake")
        self.assertTrue(any("Sent WebSocket handshake" in msg for msg in self.logger.messages))

    def test_send_handshake_blocks_when_not_connected(self) -> None:
        self.manager.handshake_payload = {"action": "handshake"}
        self.manager.send_handshake()

        self.assertFalse(self.manager.handshake_sent)
        self.assertTrue(any("not connected" in msg for msg in self.logger.messages))

    def test_on_open_auto_sends_handshake(self) -> None:
        self.manager.handshake_payload = {
            "action": "handshake",
            "clientId": "auto-client",
            "token": "secret",
        }
        self.manager.ws_app = StubWebSocketApp()
        self.manager._on_open(None)

        self.assertTrue(self.manager.connected)
        self.assertTrue(self.manager.handshake_sent)
        self.assertEqual(len(self.manager.ws_app.sent), 1)

    def test_handshake_acknowledged_on_message(self) -> None:
        self.manager.handshake_payload = {"action": "handshake"}
        self.manager.ws_app = StubWebSocketApp()
        # simulate receiving an acknowledgement message
        ack_msg = json.dumps({"action": "handshake_ack", "status": "ok"})
        self.manager._on_message(None, ack_msg)

        self.assertTrue(self.manager.handshake_acknowledged)
        self.assertTrue(any("Handshake acknowledged" in msg for msg in self.logger.messages))

    def test_auto_send_toggle_prevents_handshake_on_open(self) -> None:
        self.manager.handshake_payload = {"action": "handshake"}
        self.manager.auto_send_handshake = False
        self.manager.ws_app = StubWebSocketApp()
        self.manager._on_open(None)

        self.assertTrue(self.manager.connected)
        self.assertFalse(self.manager.handshake_sent)
        self.assertEqual(len(self.manager.ws_app.sent), 0)

    def test_prevent_duplicate_handshake_send(self) -> None:
        self.manager.connected = True
        self.manager.handshake_payload = {"action": "handshake", "clientId": "dup-client"}
        self.manager.send_handshake()
        # attempt to send again
        self.manager.send_handshake()

        self.assertEqual(len(self.manager.ws_app.sent), 1)
        self.assertTrue(any("Handshake already sent" in msg for msg in self.logger.messages))


if __name__ == '__main__':
    unittest.main()
