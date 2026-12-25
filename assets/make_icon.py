# The port's own icon: a red 4x4 with roof lights crossing a green hill at dawn (drawn here, nothing from the game)
# usage: python3 assets/make_icon.py assets/icon.png (Pillow)
from PIL import Image, ImageDraw, ImageFilter
import math, sys
S = 4; W = 512 * S
def P(*xy): return [v * S for v in xy]
img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
# sky gradient, clipped to a rounded square later
sky = Image.new("RGBA", (W, W))
sd = ImageDraw.Draw(sky)
for y in range(W):
    t = y / W
    c = (int(30 + 60 * t), int(70 + 110 * t), int(130 + 70 * t), 255)
    sd.line([(0, y), (W, y)], fill=c)
d2 = ImageDraw.Draw(sky)
d2.ellipse(P(70, 80, 170, 180), fill=(255, 236, 190, 255))           # low sun
# far ridge, near hill
d2.polygon(P(0, 300, 90, 240, 170, 275, 260, 215, 350, 265, 430, 230, 512, 270, 512, 512, 0, 512), fill=(44, 92, 88, 255))
pts = [(x, 330 - 40 * math.sin((x - 40) / 512 * math.pi * 1.2)) for x in range(0, 513, 8)]
d2.polygon([(x * S, y * S) for x, y in pts] + [(W, W), (0, W)], fill=(70, 140, 70, 255))
d2.polygon([(x * S, (y + 95) * S) for x, y in pts] + [(W, W), (0, W)], fill=(52, 104, 52, 255))
# the 4x4, tilted with the hill
car = Image.new("RGBA", (W, W), (0, 0, 0, 0))
c = ImageDraw.Draw(car)
c.rounded_rectangle(P(110, 250, 410, 330), radius=18 * S, fill=(200, 40, 36, 255))          # body
c.polygon(P(170, 252, 205, 185, 345, 185, 375, 252), fill=(200, 40, 36, 255))                # cab
c.polygon(P(188, 248, 214, 198, 268, 198, 268, 248), fill=(40, 56, 72, 255))                  # windows
c.polygon(P(280, 248, 280, 198, 336, 198, 358, 248), fill=(40, 56, 72, 255))
c.rectangle(P(205, 170, 345, 180), fill=(30, 30, 34, 255))                                   # roof bar
for x in (220, 255, 290, 325):
    c.ellipse(P(x - 11, 154, x + 11, 176), fill=(255, 226, 120, 255))                        # lights
c.rectangle(P(110, 292, 410, 302), fill=(245, 245, 240, 255))                                # stripe
c.rectangle(P(395, 262, 418, 282), fill=(255, 240, 170, 255))                                # headlight
for cx in (170, 350):                                                                         # wheels
    c.ellipse(P(cx - 52, 290, cx + 52, 394), fill=(24, 24, 26, 255))
    for k in range(12):
        a = k * math.pi / 6
        x, y = cx + 52 * math.cos(a), 342 + 52 * math.sin(a)
        c.ellipse(P(x - 8, y - 8, x + 8, y + 8), fill=(24, 24, 26, 255))
    c.ellipse(P(cx - 24, 318, cx + 24, 366), fill=(190, 192, 196, 255))
    c.ellipse(P(cx - 8, 334, cx + 8, 350), fill=(60, 60, 64, 255))
car = car.rotate(9, resample=Image.BICUBIC, center=(260 * S, 300 * S), translate=(-10 * S, 10 * S))
shadow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
ImageDraw.Draw(shadow).ellipse(P(80, 395, 440, 430), fill=(0, 0, 0, 90))
sky = Image.alpha_composite(sky, shadow.filter(ImageFilter.GaussianBlur(8 * S)))
# mud flying off the back wheel
m = ImageDraw.Draw(sky)
for x, y, r in ((70, 330, 12), (45, 300, 8), (92, 290, 7), (30, 350, 6), (60, 262, 5)):
    m.ellipse(P(x - r, y - r, x + r, y + r), fill=(78, 54, 34, 255))
sky = Image.alpha_composite(sky, car)
mask = Image.new("L", (W, W), 0)
ImageDraw.Draw(mask).rounded_rectangle(P(16, 16, 496, 496), radius=90 * S, fill=255)
img.paste(sky, (0, 0), mask)
img.resize((512, 512), Image.LANCZOS).save(sys.argv[1])
