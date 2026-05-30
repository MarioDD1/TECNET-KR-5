from fastapi import WebSocket


class RoomManager:
    def __init__(self) -> None:
        self.rooms: dict[str, dict[str, list[WebSocket]]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms.setdefault(room_id, {}).setdefault(username, []).append(websocket)

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        room = self.rooms.get(room_id)
        if not room:
            return
        connections = room.get(username, [])
        if websocket in connections:
            connections.remove(websocket)
        if not connections:
            room.pop(username, None)
        if not room:
            self.rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict[str, object]) -> None:
        room = self.rooms.get(room_id, {})
        for connections in list(room.values()):
            for websocket in list(connections):
                await websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return sorted(self.rooms.get(room_id, {}).keys())

    def clear(self) -> None:
        self.rooms.clear()


manager = RoomManager()

