FROM python:3.11-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg espeak-ng libcairo2-dev pkg-config fonts-noto-core build-essential git ca-certificates && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir pycairo cairosvg pillow numpy edge-tts imageio-ffmpeg av
ENV CARTOON_SINHALA_FONT=/usr/share/fonts/truetype/noto/NotoSansSinhala-Regular.ttf
RUN python -c "import cairo,cairosvg,PIL,numpy,av,edge_tts" && ffmpeg -version && test -f "$CARTOON_SINHALA_FONT"
