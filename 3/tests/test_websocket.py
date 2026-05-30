import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.main import app
from app.rooms import manager


@pytest.fixture
def client():
    manager.clear()
    return TestClient(app)


def skip_join(websocket):
    event = websocket.receive_json()
    assert event["type"] == "join"


def test_connect_with_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        skip_join(websocket)
        assert client.get("/rooms/python/users").json()["users"] == ["alice"]


def test_send_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        skip_join(websocket)
        websocket.send_json({"type": "message", "text": "Hello"})
        assert websocket.receive_json() == {
            "type": "message",
            "room_id": "python",
            "username": "alice",
            "text": "Hello",
        }


def test_two_clients_receive_same_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        skip_join(alice)
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            assert alice.receive_json()["type"] == "join"
            skip_join(bob)
            alice.send_json({"type": "message", "text": "Hi"})
            assert alice.receive_json()["text"] == "Hi"
            assert bob.receive_json()["text"] == "Hi"


def test_different_rooms_do_not_receive_foreign_messages(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as python_room:
        skip_join(python_room)
        with client.websocket_connect("/ws/rooms/js?username=bob") as js_room:
            skip_join(js_room)
            python_room.send_json({"type": "message", "text": "Only python"})
            assert python_room.receive_json()["room_id"] == "python"
            js_room.send_json({"type": "message", "text": "Only js"})
            assert js_room.receive_json()["room_id"] == "js"


def test_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        skip_join(websocket)
        websocket.send_json({"type": "message", "text": "x" * 301})
        assert websocket.receive_json() == {"type": "error", "detail": "Message is too long"}


def test_user_removed_after_disconnect(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        skip_join(websocket)
        assert "alice" in client.get("/rooms/python/users").json()["users"]
    assert "alice" not in client.get("/rooms/python/users").json()["users"]


def test_blank_username_is_rejected(client):
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/rooms/python?username=   "):
            pass

