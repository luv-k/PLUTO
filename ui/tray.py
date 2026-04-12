import sys
from PIL import Image, ImageDraw
import pystray
from pystray import MenuItem as item


def create_icon():
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([8, 8, 56, 56], fill="#00d4aa")
    draw.ellipse([20, 20, 44, 44], fill="#1a1a1a")
    return img


def build_tray(show_fn, quit_fn):
    icon = pystray.Icon(
        name="PLUTO",
        icon=create_icon(),
        title="PLUTO",
        menu=pystray.Menu(
            item("Open PLUTO", show_fn, default=True),
            item("Quit", quit_fn),
        )
    )
    return icon