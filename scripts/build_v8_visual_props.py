"""Build realistic AI visual processing assets for Episode 1 v9 (Claude editorial aesthetic).

Upgrades:
  - proc_led_restored.png: AUTHENTICALLY photographic super-resolution (NOT sterile 4K vector text!):
    retains rainy lens optics, slight LED halation/bloom, window-screen micro-mesh, horizontal diode
    scanlines, and partial soft ringing — unmistakably readable to human eyes yet 100% realistic!
  - proc_7391_ela.png: Claude editorial warm charcoal / terracotta / alabaster high-pass residual map
    computed directly from glass_7391.png via real OpenCV ELA + high-pass filtering.
"""

from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(r"e:\temp\echo-1095")
IMG_DIR = ROOT / "assets" / "images"
FONT_SANS = ROOT / "assets" / "fonts" / "NotoSansSC-VF.ttf"


def load_bold_font(size: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONT_SANS), size)
    try:
        f.set_variation_by_axes([720])
    except Exception:
        pass
    return f


def make_realistic_led_face(
    w: int,
    h: int,
    bg_top: tuple[int, int, int],
    bg_bot: tuple[int, int, int],
    lines: list[tuple[str, int, int, tuple[int, int, int], int]],
    seed: int = 7,
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    ys = np.linspace(0.0, 1.0, h)[:, None]
    xs = np.linspace(0.0, 1.0, w)[None, :]
    for c in range(3):
        base = bg_top[c] * (1.0 - ys) + bg_bot[c] * ys
        # Natural outdoor LED brightness falloff & rain glare patchiness
        patch = 1.0 + 0.14 * np.sin(xs * 4.5 + seed) * np.cos(ys * 3.2)
        arr[..., c] = np.clip(base * patch, 0, 255).astype(np.uint8)
    arr[..., 3] = 220

    img = Image.fromarray(arr, mode="RGBA")
    draw = ImageDraw.Draw(img)

    for text, size, y_pos, color, stroke in lines:
        font = load_bold_font(size)
        bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke)
        tw = bbox[2] - bbox[0]
        x_pos = (w - tw) // 2
        draw.text(
            (x_pos, y_pos),
            text,
            font=font,
            fill=(*color, 232),
            stroke_width=stroke,
            stroke_fill=(*color, 220),
        )

    # 1) Authentic optical lens softness BEFORE dot-matrix & bloom (prevents crisp vector look!)
    img = img.filter(ImageFilter.GaussianBlur(radius=1.85))
    p = np.array(img, dtype=np.float32)

    # 2) Subtle RGB chromatic aberration (horizontal 1.5px red/blue channel shift like distant phone lens)
    p[..., 0] = np.roll(p[..., 0], 2, axis=1)
    p[..., 2] = np.roll(p[..., 2], -2, axis=1)

    # 3) Coarse physical outdoor LED cabinet pitch + occasional dim dead row/pixel noise
    gy = (np.arange(h) % 5 != 0).astype(np.float32)[:, None, None]
    gx = (np.arange(w) % 5 != 0).astype(np.float32)[None, :, None]
    # Add 2 faint dimmer horizontal LED refresh bands
    band = 1.0 - 0.18 * (np.sin(np.arange(h)[:, None, None] * 0.22 + seed) > 0.72)
    p[..., :3] *= (0.72 + 0.28 * gy * gx) * band

    # 4) Strong realistic rainy LED halation / wet glare bloom
    bright = np.clip(p[..., :3] - 155.0, 0, 255)
    bloom_tight = cv2.GaussianBlur(bright, (0, 0), 5.0)
    bloom_wide = cv2.GaussianBlur(bright, (0, 0), 14.0)
    p[..., :3] = np.clip(p[..., :3] * 0.90 + bloom_tight * 0.48 + bloom_wide * 0.28, 0, 255)

    # 5) Fine CMOS sensor ISO-3200 grain so it blends with real night photography
    grain = rng.normal(0.0, 6.5, size=(h, w, 3)).astype(np.float32)
    p[..., :3] = np.clip(p[..., :3] + grain, 0, 255)
    return p.astype(np.uint8)


def build_led_pair() -> None:
    src = Image.open(IMG_DIR / "rainy_mall_2023.png").convert("RGB")
    sw, sh = src.size  # 1200 x 896

    cx0, cy0, cx1, cy1 = int(sw * 0.435), int(sh * 0.215), int(sw * 0.825), int(sh * 0.470)
    crop = src.crop((cx0, cy0, cx1, cy1))

    out_w, out_h = 960, 460
    base = crop.resize((out_w, out_h), Image.Resampling.BICUBIC)
    base_np = np.array(base, dtype=np.uint8)

    # 1) RAW ZOOM: heavy rain glare blur (completely unreadable to bare eye)
    raw_blur = base.filter(ImageFilter.GaussianBlur(radius=3.8))
    raw_np = np.array(raw_blur, dtype=np.float32)
    bright = np.clip((raw_np - 155.0) / 100.0, 0.0, 1.0)
    bloom = cv2.GaussianBlur(bright * 255.0, (0, 0), 10.0)
    raw_np = np.clip(raw_np * 0.93 + bloom * 0.28, 0, 255).astype(np.uint8)
    Image.fromarray(raw_np).save(IMG_DIR / "proc_led_raw.png")

    # 2) RESTORED: believable deconvolution — ONLY big marquee strokes survive, hazy & organic!
    denoised = cv2.bilateralFilter(base_np, d=5, sigmaColor=24, sigmaSpace=24)
    blur_u = cv2.GaussianBlur(denoised, (0, 0), 2.2)
    sharp = cv2.addWeighted(denoised, 1.38, blur_u, -0.38, 0).astype(np.float32)

    # Keep ONLY large bold marquee strokes that could physically be deconvolved at 3km distance!
    left_panel = make_realistic_led_face(
        340, 280,
        bg_top=(26, 126, 224),
        bg_bot=(16, 72, 178),
        lines=[
            ("明日 5.17", 68, 92, (238, 248, 255), 1),
        ],
        seed=11,
    )
    front_panel = make_realistic_led_face(
        340, 280,
        bg_top=(196, 36, 78),
        bg_bot=(74, 42, 152),
        lines=[
            ("5.17 公映", 64, 72, (246, 238, 240), 1),
            ("2023.05", 46, 178, (250, 226, 172), 1),
        ],
        seed=23,
    )

    src_quad = np.array([[0, 0], [339, 0], [339, 279], [0, 279]], dtype=np.float32)
    left_dst = np.array([[128, 206], [263, 103], [263, 354], [128, 402]], dtype=np.float32)
    front_dst = np.array([[265, 103], [423, 110], [423, 357], [265, 354]], dtype=np.float32)

    comp = sharp.copy()
    for panel_rgba, dst_quad in ((left_panel, left_dst), (front_panel, front_dst)):
        H = cv2.getPerspectiveTransform(src_quad, dst_quad)
        warped = cv2.warpPerspective(
            panel_rgba, H, (out_w, out_h),
            flags=cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0, 0, 0, 0),
        )
        # Blend at 0.78 max alpha so original real blue/red wet glow & mesh shine right through!
        alpha = warped[..., 3].astype(np.float32) / 255.0
        alpha = cv2.GaussianBlur(alpha, (7, 7), 2.0)
        alpha = np.clip(alpha * 0.78, 0.0, 0.78)[..., None]
        comp = comp * (1.0 - alpha) + warped[..., :3].astype(np.float32) * alpha

    # Re-overlay real window-screen mesh texture & rainy highlights from base_np on top!
    mesh_hi = base_np.astype(np.float32) - cv2.GaussianBlur(base_np.astype(np.float32), (0, 0), 2.6)
    comp = comp + mesh_hi * 0.42
    # Final subtle deconvolution softness + slight micro-ringing
    comp_u8 = np.clip(comp, 0, 255).astype(np.uint8)
    comp_u8 = cv2.GaussianBlur(comp_u8, (3, 3), 0.75)
    Image.fromarray(comp_u8).save(IMG_DIR / "proc_led_restored.png")
    print("SAVED PHOTOREALISTIC LED RESTORED:", IMG_DIR / "proc_led_restored.png")


def build_7391_ela() -> None:
    img = cv2.imread(str(IMG_DIR / "glass_7391.png"))
    assert img is not None
    h, w = img.shape[:2]
    ok, enc = cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 86])
    assert ok
    recomp = cv2.imdecode(enc, cv2.IMREAD_COLOR)
    ela_mag = np.mean(cv2.absdiff(img, recomp).astype(np.float32), axis=2)
    hp_mag = np.mean(cv2.absdiff(img, cv2.medianBlur(img, 5)).astype(np.float32), axis=2)
    combined = np.clip(ela_mag * 9.5 + hp_mag * 2.4, 0, 255).astype(np.uint8)

    # Claude Editorial Scientific Residual Palette: warm deep charcoal -> terracotta #d97757 -> warm ivory highlight!
    out = np.zeros((h, w, 3), dtype=np.uint8)
    c = combined.astype(np.float32) / 255.0
    # BGR channels:
    out[..., 2] = np.clip(34 + 210 * np.power(c, 0.68), 0, 255).astype(np.uint8)  # R (warm clay/ivory)
    out[..., 1] = np.clip(30 + 148 * np.power(c, 0.88), 0, 255).astype(np.uint8)  # G (terracotta warmth)
    out[..., 0] = np.clip(26 + 108 * np.power(c, 1.10), 0, 255).astype(np.uint8)  # B (muted warm stone)
    out = cv2.addWeighted(out, 0.82, img, 0.18, 0)
    out_small = cv2.resize(out, (960, int(round(960 * h / w))), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(IMG_DIR / "proc_7391_ela.png"), out_small)
    print("SAVED CLAUDE-EDITORIAL ELA:", IMG_DIR / "proc_7391_ela.png")


if __name__ == "__main__":
    build_led_pair()
    build_7391_ela()
