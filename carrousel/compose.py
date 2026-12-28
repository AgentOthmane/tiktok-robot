# Monte les 10 images d'un carrousel (1080x1920). Usage : compose.py <post>
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps

W, H = 1080, 1920
post = sys.argv[1]
P = json.load(open(f"carrousel/posts/{post}.json", encoding="utf-8"))

def font(size, weight="Bold"):
    f = ImageFont.truetype("mont.ttf", size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f

def art(i, bright=1.0):
    im = ImageOps.fit(Image.open(f"img/{post}__{i}.jpg").convert("RGB"), (W, H), Image.LANCZOS)
    return ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(0.85)).enhance(bright)

def mention(im):
    # TikTok demande de signaler les images faites par IA, et Buffer ne peut pas activer l'étiquette sur les photos
    d = ImageDraw.Draw(im); f = font(30, "SemiBold")
    d.text((42, 212), "Illustration IA", font=f, fill=(0, 0, 0))
    d.text((40, 210), "Illustration IA", font=f, fill=(225, 225, 225))
    return im

def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > width and cur:
            lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]

def blocks(im, paras, size=44, gap=56, center=0.5):
    # cadres blancs arrondis autour de chaque ligne, comme le texte TikTok des anciens posts
    d = ImageDraw.Draw(im); f = font(size, "SemiBold"); lh = int(size * 1.42)
    groups = [[l for part in p.split("\n") for l in wrap(d, part, f, 820)] for p in paras]
    total = sum(len(g) * lh for g in groups) + gap * (len(groups) - 1)
    y = int(H * center - total / 2)
    for g in groups:
        boxes = []
        for i, line in enumerate(g):
            tw = d.textlength(line, font=f)
            boxes.append((W/2 - tw/2 - 24, y + i*lh - 6, W/2 + tw/2 + 24, y + (i+1)*lh + 8))
        for b in boxes: d.rounded_rectangle(b, 18, fill="white")
        for i, line in enumerate(g):
            d.text((W/2, y + i*lh + lh/2 + 1), line, font=f, fill="black", anchor="mm")
        y += len(g) * lh + gap
    return im

def centered(d, y, text, size, weight="ExtraBold"):
    f = font(size, weight)
    d.text((W/2+3, y+4), text, font=f, fill=(0, 0, 0), anchor="mm")
    d.text((W/2, y), text, font=f, fill="white", anchor="mm")

def cover():
    im = art(0, 0.62); d = ImageDraw.Draw(im)
    centered(d, 700, P["title"], 230, "Black")
    size = 82
    while any(d.textlength(t, font=font(size, "ExtraBold")) > 960 for t in P["subtitle"]): size -= 2
    for i, t in enumerate(P["subtitle"]):
        centered(d, 880 + i*108, t, size)
    return mention(im)

slides = [cover()]
for n, s in enumerate(P["subjects"]):
    slides.append(mention(blocks(art(1 + 2*n), [s["label"]], size=58, center=s.get("label_y", 0.5))))
    slides.append(mention(blocks(art(2 + 2*n, 0.55), s["texts"], size=42)))
logo = Image.open("carrousel/logo.png").convert("RGB")
bg = logo.getpixel((logo.width-8, 8))
end = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(end)
d.text((W/2, 430), "ABONNE-TOI !", font=font(112, "Black"), fill=(20, 50, 75), anchor="mm")
# le fichier du logo rogne le cercle extérieur : on le redessine en entier
S, cx, cy = 4, 431, 427
canvas = Image.new("RGB", (900*S, 900*S), bg)
mask = Image.new("L", logo.size, 0)
ImageDraw.Draw(mask).ellipse((cx-423, cy-423, cx+423, cy+423), fill=255)
canvas.paste(logo.resize((logo.width*S, logo.height*S), Image.LANCZOS), ((450-cx)*S, (450-cy)*S), mask.resize((logo.width*S, logo.height*S)))
ImageDraw.Draw(canvas).ellipse(((450-440)*S, (450-440)*S, (450+440)*S, (450+440)*S), outline=(16, 48, 74), width=19*S)
end.paste(canvas.resize((960, 960), Image.LANCZOS), ((W-960)//2, 630))
slides.append(end)
os.makedirs(f"sortie/{post}", exist_ok=True)
for i, s in enumerate(slides, 1):
    s.save(f"sortie/{post}/slide-{i:02d}.jpg", quality=92)
sheet = Image.new("RGB", (5*360, 2*640), "black")
for i, s in enumerate(slides):
    sheet.paste(s.resize((360, 640)), ((i % 5)*360, (i//5)*640))
sheet.save(f"sortie/{post}/planche.jpg", quality=88)
print(post, len(slides), "images")
