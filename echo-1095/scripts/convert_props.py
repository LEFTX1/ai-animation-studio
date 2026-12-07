from pathlib import Path
from PIL import Image

OUT = Path(r"e:\temp\echo-1095\assets\images")
OUT.mkdir(parents=True, exist_ok=True)
ART = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\a570fee7-1dab-44dd-abcb-10f1ee5132f2")

pairs = [
    ("sdcard_book_spine_1796503934873.jpg", "sdcard_book_spine.png"),
    ("relay_box_corner_1796503944444.jpg", "relay_box_corner.png"),
    ("puddle_cat_idcard_1796503954546.jpg", "puddle_cat_idcard.png"),
    ("book_endpage_phone_1796503892845.jpg", "book_endpage_phone.png"),
]

for src, dst in pairs:
    im = Image.open(ART / src).convert("RGB")
    im.save(OUT / dst, format="PNG")
    print(f"Saved {OUT / dst}: {im.size}")
