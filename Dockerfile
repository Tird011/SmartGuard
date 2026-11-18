# SmartGuard-Vision - Phase 1 container (Linux image, CPU only).
#   docker compose build
#   docker compose run --rm tests        # full test suite, no screen needed
#   docker compose up smartguard         # the app (see README "Docker" for display/camera)
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    QT_QPA_PLATFORM=xcb \
    QT_X11_NO_MITSHM=1 \
    SG_DATA_DIR=/data

# Qt (xcb) + OpenCV runtime libraries, fonts, camera tools.
RUN apt-get update && apt-get install -y --no-install-recommends \
        libgl1 libglib2.0-0 libegl1 libdbus-1-3 libfontconfig1 libxkbcommon-x11-0 \
        libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-randr0 libxcb-render-util0 \
        libxcb-shape0 libxcb-xinerama0 libxcb-xkb1 libxcb-cursor0 libxcb-xfixes0 \
        libx11-xcb1 libxrender1 libxi6 libsm6 libxext6 fonts-dejavu-core v4l-utils \
    && rm -rf /var/lib/apt/lists/*

# Non-root user that may use cameras (video) and USB serial ports (dialout).
RUN useradd --create-home --uid 1000 app && usermod -aG video,dialout app

WORKDIR /app

# 1) CPU-only PyTorch first: about 1/4 the size of the default CUDA build.
RUN pip install --index-url https://download.pytorch.org/whl/cpu torch torchvision

# 2) The rest of the dependencies (cached unless requirements.txt changes).
COPY requirements.txt .
RUN pip install -r requirements.txt pytest

# 3) Bake the EasyOCR English models into the image, so ID/COR scanning works offline.
ARG PRELOAD_OCR=1
USER app
RUN if [ "$PRELOAD_OCR" = "1" ]; then \
        python -c "import easyocr; easyocr.Reader(['en'], gpu=False, verbose=False)"; fi

# 4) The application code (changes most often, so it is copied last).
COPY --chown=app:app . .
USER root
RUN mkdir -p /data /app/models && chown app:app /data /app/models
USER app

VOLUME ["/data"]
CMD ["python", "main.py"]
