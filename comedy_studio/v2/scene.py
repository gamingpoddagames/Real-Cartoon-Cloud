
from pathlib import Path
import cairosvg

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"
OUTPUT.mkdir(exist_ok=True)

def render_scene():
    from backgrounds import draw_background
    from vehicles import draw_bus
    from characters import draw_characters

    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg"
         width="3840" height="2160"
         viewBox="0 0 1920 1080">

        {draw_background()}
        {draw_bus()}
        {draw_characters()}

    </svg>
    """

    cairosvg.svg2png(
        bytestring=svg.encode("utf-8"),
        write_to=str(OUTPUT / "scene.png")
    )

if __name__ == "__main__":
    render_scene()

