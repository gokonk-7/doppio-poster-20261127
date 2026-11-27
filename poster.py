#!/usr/bin/env python3
"""Render the Doppio poster (entry.png), 1200x1200, drawn with Pillow.

Creative: dark brand-purple poster, the official Doppio logo rendered
unaltered from the SVG geometry in RULES.txt (dark-background variant:
#3B2C56 -> #F3EEE9), a three-line hook, a mock transcript card showing
Bangla-English code-switching mid-sentence with speaker labels and
timestamps, the brief's fact chips, and the free-trial CTA.

Only facts from RULES.txt are used: AI note taker for meetings, classes
and calls; 60+ languages incl. Bangla-English mid-sentence; no bot;
audio isn't kept; summary + action items right after the meeting;
speaker labels; Ask Doppio with timestamped answers; free 2 hours a
month, no card. Rendered at 2x and downscaled for smooth edges.

Second pass: semi-transparent shapes are drawn on a separate overlay
layer and composited (PIL ImageDraw does not alpha-blend RGBA fills),
and the transcript card geometry was tightened so no line is clipped.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor
W, H = 1200 * S, 1200 * S
MARGIN = 90 * S
CONTENT = W - 2 * MARGIN   # max text width

CREAM = (243, 238, 233)   # #F3EEE9
CORAL = (240, 102, 74)    # #F0664A
PEACH = (244, 164, 126)   # #F4A47E
MUTED = (185, 168, 214)   # soft lavender for secondary text
CARD_BG = (46, 32, 78)

FONT_DIR = "/tmp"
F700 = os.path.join(FONT_DIR, "Outfit-Bold.ttf")
F600 = os.path.join(FONT_DIR, "Outfit-600.ttf")
F400 = os.path.join(FONT_DIR, "Outfit-400.ttf")


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def render_logo(scale):
    """Render the official Doppio logo SVG (viewBox 0 0 330 100) unaltered.

    Dark-background variant per RULES.txt: every #3B2C56 becomes #F3EEE9.
    Geometry, colours and Outfit 700 wordmark are exactly as given.
    Returns an RGBA image of size (330*scale, 100*scale).
    """
    w, h = int(330 * scale), int(100 * scale)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = scale  # viewBox units -> px

    # Main circle (#3B2C56 -> #F3EEE9 on dark backgrounds).
    d.ellipse([(42 - 26) * k, (46 - 26) * k,
               (42 + 26) * k, (46 + 26) * k], fill=CREAM + (255,))
    # Coral circle.
    d.ellipse([(62 - 22) * k, (58 - 22) * k,
               (62 + 22) * k, (58 + 22) * k], fill=CORAL + (255,))
    # Overlap lens: coral circle clipped to the main circle, #F4A47E.
    lens = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lens)
    dl.ellipse([(62 - 22) * k, (58 - 22) * k,
                (62 + 22) * k, (58 + 22) * k], fill=PEACH + (255,))
    mask = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(mask)
    dm.ellipse([(42 - 26) * k, (46 - 26) * k,
                (42 + 26) * k, (46 + 26) * k], fill=255)
    img.paste(lens, (0, 0), Image.composite(lens.split()[3],
                                            Image.new("L", (w, h), 0), mask))

    # Wordmark: "Dop" + coral "p" + "io", Outfit 700, 50 units.
    f = ImageFont.truetype(F700, int(50 * k))
    x = 100 * k
    baseline = 68 * k
    for text, color in (("Dop", CREAM), ("p", CORAL), ("io", CREAM)):
        d.text((x, baseline), text, font=f, fill=color + (255,), anchor="ls")
        x += d.textlength(text, font=f)
    return img


def draw_centered(draw, y, text, fnt, color, tracking=0):
    """Draw text centred on W, with optional letter tracking."""
    if tracking:
        text = "".join(ch + " " * tracking for ch in text).rstrip()
    w = draw.textlength(text, font=fnt)
    draw.text(((W - w) / 2, y), text, font=fnt, fill=color)


def fit_font(draw, text, path, size, max_w):
    """Largest font size (<= size) at which text fits max_w."""
    while size > 20:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 4
    return font(path, size)


def main():
    # Background: deep-purple vertical gradient + soft glow circles.
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    top, bottom = (32, 22, 54), (58, 36, 96)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, y / H))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-260 * S, -320 * S, 700 * S, 420 * S], fill=CORAL + (26,))
    gd.ellipse([700 * S, 900 * S, 1500 * S, 1500 * S], fill=(120, 80, 200, 40))
    img = Image.alpha_composite(img.convert("RGBA"), glow)

    # Overlay for every semi-transparent shape (ImageDraw on RGBA does
    # not blend alpha, so these go on their own layer, composited once).
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Faint dot grid for texture.
    for gy in range(40, H, 46 * S):
        for gx in range(40, W, 46 * S):
            od.ellipse([gx - 2, gy - 2, gx + 2, gy + 2],
                       fill=(255, 255, 255, 12))

    # --- Official logo, centred, top ---
    logo = render_logo(1.8 * S)
    img.paste(logo, ((W - logo.width) // 2, 56 * S), logo)
    d = ImageDraw.Draw(img)

    # --- Eyebrow ---
    draw_centered(d, 268 * S, "AI NOTE TAKER  ·  60+ LANGUAGES",
                  font(F600, 34), CORAL, tracking=1)

    # --- Headline (auto-fit to the content width) ---
    y = 318 * S
    for line, color in (("Meetings, classes", CREAM),
                        ("and calls.", CREAM),
                        ("Noted.", CORAL)):
        f = fit_font(d, line, F700, 110, CONTENT)
        draw_centered(d, y, line, f, color)
        y += 122 * S

    # --- Soundwave strip (on the overlay) ---
    wave_y = 730 * S
    n = 41
    span = 760 * S
    for i in range(n):
        t = i / (n - 1)
        hgt = (0.35 + 0.65 * abs(math.sin(i * 0.9))
               * abs(math.sin(i * 0.37 + 1.2))) * 56 * S
        x = (W - span) / 2 + t * span
        col = CORAL if i % 5 == 2 else PEACH if i % 5 == 4 else CREAM
        alpha = 220 if i % 5 in (2, 4) else 120
        od.rounded_rectangle([x - 5 * S, wave_y - hgt / 2,
                              x + 5 * S, wave_y + hgt / 2],
                             radius=5 * S, fill=col + (alpha,))

    # --- Transcript card ---
    card = [MARGIN, 806 * S, W - MARGIN, 806 * S + 200 * S]
    d.rounded_rectangle(card, radius=30 * S, fill=CARD_BG + (255,))
    od.rounded_rectangle(card, radius=30 * S,
                         outline=(255, 255, 255, 70), width=2 * S)
    cx = MARGIN + 44 * S
    cy = 806 * S + 24 * S
    f_meta = font(F600, 26)
    f_line = font(F400, 40)
    d.text((cx, cy), "00:12  ·  SPEAKER 1", font=f_meta, fill=MUTED)
    d.text((cx, cy + 34 * S), "Let's move the launch to Friday.",
           font=f_line, fill=CREAM)
    cy2 = cy + 86 * S
    d.text((cx, cy2), "00:47  ·  SPEAKER 2", font=f_meta, fill=MUTED)
    d.text((cx, cy2 + 34 * S), "Thik achhe — Friday it is.",
           font=f_line, fill=CREAM)
    # "Bangla + English" tag, top-right of the card.
    tag = "Bangla + English"
    tf = font(F600, 26)
    tw = d.textlength(tag, font=tf) + 28 * S
    tx = card[2] - 30 * S - tw
    ty = 806 * S + 20 * S
    d.rounded_rectangle([tx, ty, tx + tw, ty + 44 * S], radius=22 * S,
                        fill=CORAL + (255,))
    d.text((tx + 14 * S, ty + 22 * S), tag, font=tf, fill=(255, 255, 255),
           anchor="lm")

    # --- Fact chips (pills on the overlay, text on the poster) ---
    chips = ["No bot joins", "Audio isn't kept", "Summary & action items"]
    f_chip = font(F600, 28)
    widths = [d.textlength(c, font=f_chip) + 36 * S for c in chips]
    total = sum(widths) + 14 * S * (len(chips) - 1)
    x = (W - total) / 2
    chip_y = 1032 * S
    for c, w in zip(chips, widths):
        od.rounded_rectangle([x, chip_y, x + w, chip_y + 52 * S],
                             radius=26 * S, fill=(255, 255, 255, 26))
        d.text((x + w / 2, chip_y + 26 * S), c, font=f_chip, fill=CREAM,
               anchor="mm")
        x += w + 14 * S

    # --- CTA ---
    draw_centered(d, 1108 * S, "Try free: heydoppio.com",
                  font(F700, 46), CREAM)
    draw_centered(d, 1154 * S, "Free 2 hours a month  ·  No card",
                  font(F400, 32), MUTED)

    # Composite the overlay, downscale to 1200x1200 and save.
    img = Image.alpha_composite(img, overlay)
    out = img.convert("RGB").resize((1200, 1200), Image.LANCZOS)
    here = os.path.dirname(os.path.abspath(__file__))
    out.save(os.path.join(here, "entry.png"), optimize=True)
    print("wrote entry.png", out.size)


if __name__ == "__main__":
    main()
