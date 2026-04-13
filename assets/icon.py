from PIL import Image, ImageDraw
import os

def generate_ico():
    sizes = [16, 32, 48, 64, 128, 256]
    frames = []

    for size in sizes:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # outer circle
        margin = size // 8
        draw.ellipse(
            [margin, margin, size - margin, size - margin],
            fill="#00d4aa"
        )

        # inner circle
        inner_margin = size // 3
        draw.ellipse(
            [inner_margin, inner_margin, size - inner_margin, size - inner_margin],
            fill="#1a1a1a"
        )

        frames.append(img)

    os.makedirs("assets", exist_ok=True)
    frames[0].save(
        "assets/pluto.ico",
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=frames[1:]
    )
    print("Icon generated at assets/pluto.ico")

if __name__ == "__main__":
    generate_ico()