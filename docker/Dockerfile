# Coqui TTS with XTTS v2 - Turkish Support
# Using pre-built image to avoid network issues
FROM ghcr.io/coqui-ai/tts:latest

WORKDIR /app

# Copy API server
COPY tts_server.py /app/

# Install gunicorn
RUN pip install --no-cache-dir gunicorn

EXPOSE 5002

# Override entrypoint and run gunicorn
ENTRYPOINT []
CMD ["/usr/bin/python3", "-m", "gunicorn", "-b", "0.0.0.0:5002", "-w", "1", "--timeout", "300", "tts_server:app"]
