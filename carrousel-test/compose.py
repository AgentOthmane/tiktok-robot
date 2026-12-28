# Compose les 10 images du carrousel (1080x1920) à partir des peintures.
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps

W, H, DIR = 1080, 1920, "carrousel-test"
def font(size, weight="Bold"):
    f = ImageFont.truetype("mont.ttf", size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f

def art(name, bright=1.0):
    im = Image.open(f"{DIR}/{name}.jpg").convert("RGB")
    im = ImageOps.fit(im, (W, H), Image.LANCZOS)
    return ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(0.85)).enhance(bright)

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
    im = art("0-couverture", 0.62); d = ImageDraw.Draw(im)
    centered(d, 700, "TOP 4", 230, "Black")
    for i, (t, s) in enumerate([("DES CATASTROPHES", 82), ("QU’UN POUVOIR", 82), ("A VOULU CACHER", 82)]):
        centered(d, 880 + i*108, t, s)
    return im

SUJETS = [
 ("1-tchernobyl", "Tchernobyl, URSS, 1986", [
  "26 avril 1986. Un réacteur nucléaire explose. À 3 km, les habitants de Pripiat ne sont pas prévenus.",
  "Pendant 36 heures, la ville continue de vivre sous la radiation. Personne n’est évacué.",
  "Le monde s’inquiète quand des capteurs s’affolent… en Suède. Moscou n’avoue que le 28 avril."]),
 ("2-kychtym", "Kychtym, URSS, 1957", [
  "Dans l’Oural, une cuve de déchets nucléaires explose. L’usine est secrète, elle n’est sur aucune carte.",
  "Des villages entiers sont évacués puis rasés. Les habitants partent sans savoir pourquoi.",
  "270 000 personnes vivaient dans la zone touchée. L’URSS ne reconnaît la catastrophe qu’en 1989."]),
 ("3-famine", "La grande famine\nChine, 1959", [
  "Le pouvoir annonce des récoltes record. Les chiffres sont très largement gonflés.",
  "L’État réquisitionne le grain et continue d’en exporter, pendant que les campagnes meurent de faim.",
  "Au moins 15 millions de morts selon les estimations. La Chine n’a jamais publié de bilan précis."]),
 ("4-minamata", "Minamata, Japon\nannées 1950", [
  "Des chats se mettent à convulser. Puis des habitants perdent la vue, l’ouïe et le contrôle de leur corps.",
  "Une usine rejette du mercure dans la baie. Son propre médecin la met en cause : ses essais sont étouffés.",
  "Les rejets continuent jusqu’en 1968. Des milliers de victimes seront reconnues, beaucoup d’autres refusées."]),
]

slides = [cover()]
for name, label, paras in SUJETS:
    slides.append(blocks(art(name), [label], size=58, center=0.34 if "famine" in name else 0.5))
    slides.append(blocks(art(name, 0.55), paras, size=42))
logo = Image.open("carrousel-test/logo.png").convert("RGB")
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
for i, s in enumerate(slides, 1):
    s.save(f"{DIR}/slide-{i:02d}.jpg", quality=92)
sheet = Image.new("RGB", (5*360, 2*640), "black")
for i, s in enumerate(slides):
    sheet.paste(s.resize((360, 640)), ((i % 5)*360, (i//5)*640))
sheet.save("/tmp/planche.jpg", quality=88)
print(len(slides), "images")
