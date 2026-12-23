FROM python:3.11-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg espeak-ng libcairo2-dev pkg-config fonts-noto-core build-essential git curl ca-certificates && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir pycairo cairosvg pillow numpy edge-tts imageio-ffmpeg av cairocffi piper-tts==1.7.0
ENV CARTOON_SINHALA_FONT=/usr/share/fonts/truetype/noto/NotoSansSinhala-Regular.ttf
RUN python -c "import cairo,cairosvg,PIL,numpy,av,edge_tts,piper,onnxruntime; from PIL import features; assert features.check_feature('raqm')" && curl --version && ffmpeg -version && test -f "$CARTOON_SINHALA_FONT"
