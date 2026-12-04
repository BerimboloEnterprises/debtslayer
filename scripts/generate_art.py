"""Development-time artwork production: Pillow sketches -> Bedrock Stable Image Control Sketch.

Outputs static PNGs to frontend/public/art. Not used at runtime.
"""
import base64
import io
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import boto3
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "frontend" / "public" / "art"
SKETCH_DIR = Path(__file__).resolve().parent / "sketches"
OUT.mkdir(parents=True, exist_ok=True)
SKETCH_DIR.mkdir(parents=True, exist_ok=True)

STYLE = (
    "Exquisite original dark fantasy retro RPG illustration, inspired by authentic 16-bit pixel art, "
    "detailed handcrafted shading, strong readable silhouette, midnight navy background, deep purple shadows, "
    "magical pink highlights, selective golden accents, dramatic composition, premium collectible bestiary "
    "artwork, entire creature visible centered with space around it, simple dark background, "
    "no text, no watermark."
)

PROMPTS = {
    "oracle": "Ergo the Oracle, an ancient hooded wizard in deep purple robes with gold trim, glowing pink eyes under the hood, holding a glowing staff, mysterious but approachable, full figure.",
    "hydra": "A monstrous three-headed hydra with long serpentine necks, each head with glowing pink eyes and open jaws, bulky scaled body, coiled tail, menacing pose.",
    "necromancer": "A skeletal necromancer in tattered dark purple robes, hooded skull face with glowing pink eyes, raising a staff topped with a pink flame, floating scrolls around him, ominous pose.",
    "guardian": "A noble armored guardian knight golem with a huge shield and sword, gold-trimmed dark purple armor, glowing green-pink crest, standing protectively, calm and heroic pose.",
}


def new():
    im = Image.new("RGB", (512, 512), "white")
    return im, ImageDraw.Draw(im)


def sketch_oracle():
    im, d = new()
    d.polygon([(256, 90), (190, 150), (150, 440), (362, 440), (322, 150)], outline="black", width=6)  # robe+hood
    d.ellipse([220, 120, 292, 190], outline="black", width=5)  # face
    d.ellipse([234, 148, 246, 158], fill="black")
    d.ellipse([266, 148, 278, 158], fill="black")
    d.line([(370, 80), (370, 460)], fill="black", width=8)  # staff
    d.ellipse([350, 50, 390, 90], outline="black", width=5)
    d.line([(322, 230), (370, 250)], fill="black", width=6)
    d.line([(190, 260), (150, 330)], fill="black", width=6)
    return im


def sketch_hydra():
    im, d = new()
    d.ellipse([130, 300, 390, 450], outline="black", width=6)  # body
    for x, tx in [(190, 110), (256, 256), (322, 400)]:
        d.line([(x, 320), ((x + tx) / 2, 220), (tx, 130)], fill="black", width=18)
        d.ellipse([tx - 36, 90, tx + 36, 150], outline="black", width=5)
        d.ellipse([tx - 14, 112, tx - 4, 122], fill="black")
        d.ellipse([tx + 4, 112, tx + 14, 122], fill="black")
    d.arc([330, 380, 470, 480], 270, 90, fill="black", width=8)
    return im


def sketch_necromancer():
    im, d = new()
    d.polygon([(256, 100), (180, 170), (140, 450), (372, 450), (332, 170)], outline="black", width=6)
    d.ellipse([222, 120, 290, 190], outline="black", width=5)
    d.ellipse([236, 142, 248, 156], fill="black")
    d.ellipse([264, 142, 276, 156], fill="black")
    d.line([(400, 120), (400, 460)], fill="black", width=8)
    d.polygon([(400, 50), (380, 110), (420, 110)], outline="black", width=5)  # flame
    d.line([(332, 230), (400, 200)], fill="black", width=6)
    d.rectangle([90, 180, 130, 230], outline="black", width=4)
    d.rectangle([110, 270, 150, 310], outline="black", width=4)
    return im


def sketch_guardian():
    im, d = new()
    d.ellipse([216, 70, 296, 150], outline="black", width=6)  # helm
    d.rectangle([186, 150, 326, 330], outline="black", width=6)  # torso
    d.rectangle([196, 330, 246, 450], outline="black", width=6)
    d.rectangle([266, 330, 316, 450], outline="black", width=6)
    d.polygon([(100, 200), (190, 200), (190, 340), (145, 400), (100, 340)], outline="black", width=6)  # shield
    d.line([(400, 60), (400, 330)], fill="black", width=10)  # sword
    d.line([(370, 330), (430, 330)], fill="black", width=8)
    d.line([(326, 200), (400, 300)], fill="black", width=8)
    return im


SKETCHES = {
    "oracle": sketch_oracle,
    "hydra": sketch_hydra,
    "necromancer": sketch_necromancer,
    "guardian": sketch_guardian,
}


def generate(name: str) -> str:
    img = SKETCHES[name]()
    img.save(SKETCH_DIR / f"{name}.png")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    body = {
        "prompt": f"{PROMPTS[name]} {STYLE}",
        "image": base64.b64encode(buf.getvalue()).decode(),
        "control_strength": 0.35,
        "style_preset": "pixel-art",
        "output_format": "png",
    }
    client = boto3.client("bedrock-runtime", region_name="us-east-1")
    resp = client.invoke_model(
        modelId="us.stability.stable-image-control-sketch-v1:0",
        body=json.dumps(body),
        contentType="application/json",
        accept="application/json",
    )
    data = json.loads(resp["body"].read())
    if data.get("finish_reasons") and data["finish_reasons"][0]:
        return f"{name}: FAILED {data['finish_reasons']}"
    (OUT / f"{name}.png").write_bytes(base64.b64decode(data["images"][0]))
    return f"{name}: ok"


if __name__ == "__main__":
    names = sys.argv[1:] or list(SKETCHES)
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {n: ex.submit(generate, n) for n in names}
        for n, f in futs.items():
            try:
                print(f.result(), flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"{n}: ERROR {type(e).__name__}: {e}", flush=True)
