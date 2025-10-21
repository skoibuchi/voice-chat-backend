# app.py
from flask import Flask, request, send_file
from flask_socketio import SocketIO, emit
import whisper
import soundfile as sf
import numpy as np
import tempfile
import subprocess

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# M1用: GPU(MPS) or CPU
import torch
device = "mps" if torch.backends.mps.is_available() else "cpu"
model = whisper.load_model("tiny").to(device)

# VoiceVox TTSのコマンドは事前にインストールされている前提
# 例: voicevox_core --text "こんにちは" --out output.wav

@socketio.on("voice")
def handle_voice(data):
    # data: base64 で送られたマイク音声 (WAV)
    audio_bytes = data["audio_bytes"]  # ここは base64 decode して WAV へ変換
    # 一時ファイルに保存
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(audio_bytes)
        temp_wav = f.name

    # Whisperで文字起こし
    result = model.transcribe(temp_wav)
    text = result["text"]

    # VoiceVoxでTTS
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f2:
        output_wav = f2.name
    subprocess.run(["voicevox_core", "--text", text, "--out", output_wav])

    # 生成音声をブラウザへ返す
    with open(output_wav, "rb") as f:
        voice_bytes = f.read()
    emit("tts_audio", {"audio_bytes": voice_bytes})

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)
