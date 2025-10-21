import os
from flask import Flask, request
from flask_socketio import SocketIO, emit, join_room, leave_room

from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

socketio = SocketIO(
    app,
    cors_allowed_origins=[FRONTEND_URL],
)

# ルーム管理: { room_id: { sid: name } }
rooms = {}

@socketio.on('join')
def handle_join(data):
    room = data.get('room')
    name = data.get('name', 'Anonymous')
    join_room(room)

    if room not in rooms:
        rooms[room] = {}
    rooms[room][request.sid] = name

    # 参加者リストを全員に送信
    emit('participants', list(rooms[room].values()), room=room)
    print(f"{name} joined {room}")

@socketio.on('signal')
def handle_signal(data):
    room = data.get('room')
    emit('signal', data, room=room, include_self=False)

@socketio.on('disconnect')
def handle_disconnect():
    for room, participants in rooms.items():
        if request.sid in participants:
            name = participants.pop(request.sid)
            emit('participants', list(participants.values()), room=room)
            print(f"{name} left {room}")

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
