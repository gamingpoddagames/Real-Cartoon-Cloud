
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"

WIDTH = 3840
HEIGHT = 2160
FPS = 30

def render():
    OUTPUT.mkdir(exist_ok=True)

    scene = ROOT / "scene.py"

    if not scene.exists():
        raise FileNotFoundError(
            "Comedy Studio V2 scene.py is missing"
        )

    subprocess.run(
        ["python", str(scene)],
        cwd=ROOT,
        check=True
    )

if __name__ == "__main__":
    render()
