from pathlib import Path
from PIL import Image

TARGET_DIR = Path(__file__).resolve().parent / "backgrounds"
TARGET_DIR.mkdir(exist_ok=True)

SIZES = [(1280, 720)]
COLORS = [
    ((20, 40, 70), (110, 30, 130)),
    ((180, 80, 35), (240, 160, 90)),
    ((25, 110, 160), (145, 200, 220)),
    ((90, 20, 20), (220, 120, 130)),
    ((25, 80, 35), (155, 210, 140)),
]

for idx, palette in enumerate(COLORS, start=1):
    image = Image.new("RGB", SIZES[0])
    width, height = image.size
    start_color, end_color = palette
    for y in range(height):
        ratio = y / float(height - 1)
        r = int(start_color[0] * (1 - ratio) + end_color[0] * ratio)
        g = int(start_color[1] * (1 - ratio) + end_color[1] * ratio)
        b = int(start_color[2] * (1 - ratio) + end_color[2] * ratio)
        image.paste((r, g, b), [0, y, width, y + 1])

    path = TARGET_DIR / f"background_{idx}.png"
    image.save(path)
    print(f"Created {path}")

print("Generated sample backgrounds in backgrounds/.")
