import asyncio
import edge_tts
from flask import Flask, request, jsonify, Response, render_template

app = Flask(__name__)
VOICES = {
    "hi-IN-MadhurNeural": "Madhur (Hindi, male)",
    "hi-IN-SwaraNeural": "Swara (Hindi, female)",
    "en-IN-PrabhatNeural": "Prabhat (Indian English, male)",
    "en-IN-NeerjaNeural": "Neerja (Indian English, female)",
}
MAX_CHARS = 3000

async def make_audio(text, voice, rate, pitch):
    audio = bytearray()
    tts = edge_tts.Communicate(text, voice, rate=f"{rate:+d}%", pitch=f"{pitch:+d}Hz")
    async for chunk in tts.stream():
        if chunk["type"] == "audio":
            audio.extend(chunk["data"])
    return bytes(audio)

@app.get("/")
def home():
    return render_template("index.html", voices=VOICES, limit=MAX_CHARS)

@app.post("/api/tts")
def tts():
    d = request.get_json(silent=True) or {}
    text = str(d.get("text", "")).strip()
    voice = d.get("voice")
    if not text or len(text) > MAX_CHARS or voice not in VOICES:
        return jsonify(error="Text ya voice sahi nahi hai."), 400
    try:
        rate = max(-50, min(50, int(d.get("rate", 0))))
        pitch = max(-50, min(50, int(d.get("pitch", 0))))
        audio = asyncio.run(make_audio(text, voice, rate, pitch))
    except Exception:
        app.logger.exception("TTS failed")
        return jsonify(error="Audio nahi ban paya. Thodi der baad try karein."), 502
    return Response(audio, mimetype="audio/mpeg")

if __name__ == "__main__":
    app.run(debug=False)
