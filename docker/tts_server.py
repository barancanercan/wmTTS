"""
Coqui TTS Server - XTTS v2 with Turkish Support
================================================
Flask API for voice cloning TTS.
"""

import os
import sys
import tempfile
import uuid
from flask import Flask, request, jsonify, send_file
from TTS.api import TTS

app = Flask(__name__)

# Flush stdout for Docker logs
def log(msg):
    print(msg, flush=True)

# Load XTTS v2 model (multilingual with Turkish support)
log("=" * 50)
log("Loading XTTS v2 model...")

use_gpu = os.environ.get("USE_GPU", "false").lower() == "true"
log(f"USE_GPU environment variable: {use_gpu}")

# Load model with GPU if available
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2", gpu=use_gpu)

if use_gpu:
    log(">>> MODEL LOADED ON GPU (CUDA) <<<")
else:
    log(">>> MODEL LOADED ON CPU <<<")

log("=" * 50)


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "model": "xtts_v2"})


@app.route("/languages", methods=["GET"])
def languages():
    """List supported languages."""
    return jsonify({
        "languages": [
            "en", "es", "fr", "de", "it", "pt", "pl", "tr", "ru",
            "nl", "cs", "ar", "zh-cn", "ja", "hu", "ko", "hi"
        ]
    })


@app.route("/tts", methods=["POST"])
def text_to_speech():
    """
    Generate speech from text with voice cloning.

    Form data:
        - text: Text to synthesize
        - language: Language code (e.g., "tr" for Turkish)
        - speaker_wav: Reference audio file for voice cloning
        - speed: Speech speed (0.5 - 2.0, default 1.0)
    """
    try:
        text = request.form.get("text")
        language = request.form.get("language", "tr")
        speed = float(request.form.get("speed", 1.0))

        if not text:
            return jsonify({"error": "No text provided"}), 400

        # Get reference audio
        if "speaker_wav" not in request.files:
            return jsonify({"error": "No speaker_wav file provided"}), 400

        speaker_file = request.files["speaker_wav"]

        # Save reference audio temporarily
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as ref_temp:
            speaker_file.save(ref_temp.name)
            ref_path = ref_temp.name

        # Generate output path
        output_path = os.path.join(tempfile.gettempdir(), f"tts_{uuid.uuid4()}.wav")

        # Generate speech
        tts.tts_to_file(
            text=text,
            file_path=output_path,
            speaker_wav=ref_path,
            language=language,
            speed=speed
        )

        # Clean up reference file
        os.unlink(ref_path)

        # Return audio file
        return send_file(
            output_path,
            mimetype="audio/wav",
            as_attachment=True,
            download_name="output.wav"
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/tts_base64", methods=["POST"])
def text_to_speech_base64():
    """
    Generate speech and return as base64.
    Same parameters as /tts endpoint.
    """
    import base64

    try:
        text = request.form.get("text")
        language = request.form.get("language", "tr")
        speed = float(request.form.get("speed", 1.0))

        if not text:
            return jsonify({"error": "No text provided"}), 400

        if "speaker_wav" not in request.files:
            return jsonify({"error": "No speaker_wav file provided"}), 400

        speaker_file = request.files["speaker_wav"]

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as ref_temp:
            speaker_file.save(ref_temp.name)
            ref_path = ref_temp.name

        output_path = os.path.join(tempfile.gettempdir(), f"tts_{uuid.uuid4()}.wav")

        tts.tts_to_file(
            text=text,
            file_path=output_path,
            speaker_wav=ref_path,
            language=language,
            speed=speed
        )

        os.unlink(ref_path)

        # Read and encode
        with open(output_path, "rb") as f:
            audio_base64 = base64.b64encode(f.read()).decode()

        os.unlink(output_path)

        return jsonify({
            "audio": audio_base64,
            "format": "wav"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=False)
