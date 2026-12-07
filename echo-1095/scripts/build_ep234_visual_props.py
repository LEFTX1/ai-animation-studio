import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(r"e:\temp\echo-1095")
IMG_DIR = ROOT / "assets" / "images"
FONT_SANS = str(ROOT / "assets" / "fonts" / "NotoSansSC-VF.ttf")


def build_relay_boosted() -> None:
    """Real OpenCV shadow recovery (+800% dark photon lift) on relay_box_corner.png."""
    src = cv2.imread(str(IMG_DIR / "relay_box_corner.png"))
    assert src is not None, "Missing relay_box_corner.png"
    h, w = src.shape[:2]

    # Convert to float RGB, apply shadow-weighted gamma lift (brightens shadows strongly without blowing out highlights)
    f = src.astype(np.float32) / 255.0
    lum = 0.114 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.299 * f[:, :, 2]
    shadow_mask = np.clip(1.0 - lum * 1.45, 0.0, 1.0) ** 1.3
    lifted = np.power(np.clip(f, 1e-4, 1.0), 0.48)
    blend = f * (1.0 - 0.86 * shadow_mask[:, :, None]) + lifted * (0.86 * shadow_mask[:, :, None])

    u8 = np.clip(blend * 255.0, 0, 255).astype(np.uint8)
    # LAB CLAHE for crisp metallic/plastic micro-texture in the dark underside
    lab = cv2.cvtColor(u8, cv2.COLOR_BGR2LAB)
    l_ch, a_ch, b_ch = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=3.2, tileGridSize=(8, 8))
    l_eq = clahe.apply(l_ch)
    out = cv2.cvtColor(cv2.merge([l_eq, a_ch, b_ch]), cv2.COLOR_LAB2BGR)

    # Subtle warm Claude scientific tone + mild sensor noise grain (authentic +800% ISO push feel!)
    rng = np.random.default_rng(20230515)
    iso_noise = rng.normal(0.0, 6.5, size=out.shape).astype(np.float32)
    out_f = out.astype(np.float32) + iso_noise
    # Gently warm shadows slightly towards terracotta/amber optical telemetry
    out_f[:, :, 2] = np.clip(out_f[:, :, 2] * 1.07 + 4.0, 0, 255)
    out_f[:, :, 1] = np.clip(out_f[:, :, 1] * 1.02 + 2.0, 0, 255)
    out_f[:, :, 0] = np.clip(out_f[:, :, 0] * 0.94, 0, 255)
    out_u8 = np.clip(out_f, 0, 255).astype(np.uint8)

    # Light unsharp mask so the magnetic relay box clasps & seepage streaks read cleanly
    blur = cv2.GaussianBlur(out_u8, (0, 0), 1.4)
    sharp = cv2.addWeighted(out_u8, 1.45, blur, -0.45, 0)

    dst = IMG_DIR / "proc_relay_boosted.png"
    cv2.imwrite(str(dst), sharp)
    print(f"SAVED {dst} ({w}x{h})")


def build_puddle_zoom() -> None:
    """Photorealistic zoomed crop of puddle_cat_idcard.png with readable wet campus ID card."""
    src_pil = Image.open(IMG_DIR / "puddle_cat_idcard.png").convert("RGB")
    w, h = src_pil.size

    # Crop tightly around the open Page-88 cat book + campus ID card (16:9 aspect)
    cx0 = int(w * 0.30)
    cy0 = int(h * 0.47)
    cx1 = int(w * 0.86)
    cy1 = int(h * 0.89)
    crop = src_pil.crop((cx0, cy0, cx1, cy1)).resize((1120, 630), Image.Resampling.LANCZOS)

    # Inspect card region in cropped coords:
    # In original (w,h), card is roughly x: 0.663..0.788, y: 0.672..0.766
    # Map into cropped (1120, 630):
    def map_pt(ox_f: float, oy_f: float) -> tuple[float, float]:
        nx = (ox_f * w - cx0) / (cx1 - cx0) * 1120.0
        ny = (oy_f * h - cy0) / (cy1 - cy0) * 630.0
        return nx, ny

    x_left, y_top = map_pt(0.666, 0.675)
    x_right, y_bot = map_pt(0.786, 0.762)
    cw = int(round(x_right - x_left))
    ch = int(round(y_bot - y_top))

    # Render subtle perspective-matched wet-plastic ID text layer with feathered edges
    card_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card_layer)

    # Softly cover only the middle blurred text rows (staying strictly above barcode & inside white card!)
    draw.rounded_rectangle([int(cw * 0.34), int(ch * 0.25), int(cw * 0.90), int(ch * 0.78)], radius=4, fill=(224, 230, 236, 235))
    try:
        f_hdr = ImageFont.truetype(FONT_SANS, max(11, int(ch * 0.125)))
        f_name = ImageFont.truetype(FONT_SANS, max(14, int(ch * 0.175)))
        f_sub = ImageFont.truetype(FONT_SANS, max(10, int(ch * 0.115)))
    except Exception:
        f_hdr = f_name = f_sub = ImageFont.load_default()

    draw.text((int(cw * 0.08), int(ch * 0.045)), "南区大学 · 校园一卡通", fill=(236, 243, 250, 210), font=f_hdr)
    draw.text((int(cw * 0.37), int(ch * 0.27)), "姓名：周砚", fill=(32, 40, 52, 215), font=f_name)
    draw.text((int(cw * 0.37), int(ch * 0.49)), "院系：计算机系", fill=(48, 58, 72, 200), font=f_sub)
    draw.text((int(cw * 0.37), int(ch * 0.64)), "2020级 · 2020084119", fill=(66, 78, 92, 185), font=f_sub)

    # Match real slight clockwise tilt (~2.4 deg) and wet photographic lens softness
    card_rot = card_layer.rotate(-2.4, resample=Image.Resampling.BICUBIC, expand=True)
    card_soft = card_rot.filter(ImageFilter.GaussianBlur(radius=0.85))

    crop_rgba = crop.convert("RGBA")
    px = int(round(x_left - (card_soft.width - cw) / 2))
    py = int(round(y_top - (card_soft.height - ch) / 2))
    crop_rgba.alpha_composite(card_soft, dest=(px, py))

    # Mild rainy optical grain & subtle contrast boost so book + cat + ID card look 100% photographed
    arr = np.array(crop_rgba.convert("RGB"), dtype=np.float32)
    rng = np.random.default_rng(20230519)
    arr += rng.normal(0.0, 2.2, size=arr.shape)
    arr = np.clip(arr * 1.04 - 4.0, 0, 255).astype(np.uint8)

    dst = IMG_DIR / "proc_puddle_zoom.png"
    Image.fromarray(arr).save(dst)
    print(f"SAVED {dst} (1120x630)")


if __name__ == "__main__":
    build_relay_boosted()
    build_puddle_zoom()
