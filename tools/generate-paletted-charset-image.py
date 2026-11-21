import os
import sys

from PIL import Image


def main():
    """ Take a white and transparent image of a charset and expand it into
        all 16 colors in one larger image
    """
    output = Image.new("RGBA", (1024, 448))
    x = 0
    y = 0

    src = Image.open("mzx-white.png")
    palette = [
        (0, 0, 0, 255),
        (0, 0, 170, 255),
        (0, 170, 0, 255),
        (0, 170, 170, 255),
        (170, 0, 0, 255),
        (170, 0, 170, 255),
        (168, 84, 0, 255),
        (170, 170, 170, 255),
        (85, 85, 85, 255),
        (85, 85, 255, 255),
        (85, 255, 85, 255),
        (85, 255, 255, 255),
        (255, 85, 85, 255),
        (255, 85, 255, 255),
        (255, 255, 85, 255),
        (255, 255, 255, 255),
    ]

    src = Image.open("mzx-white.png")
    for n in range(0, len(palette)):
        colored = recolor_image(src.copy(), palette[n])
        output.paste(colored, (x, y))
        x += src.width
        if n == 7:
            x = 0
            y += src.height
    output.save("out2.png")

    return True


def recolor_image(im, color):
    for y in range(0, im.height):
        for x in range(0, im.width):
            px = im.getpixel((x, y))
            if px != (0, 0, 0, 0):
                im.putpixel((x, y), color)
    return im


if __name__ == '__main__':
    main()
