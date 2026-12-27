# Robot vidéos TikTok (français)
Chaque jour : choisir un sujet qui touche l'émotion (guerres, "dans la peau de…", géopolitique, science, "et si…"),
vérifier chaque fait avec des sources, réécrire script.json et scene.js, contrôler les images (cues.py), pousser sur main.

Règles validées par le propriétaire :
- 1 min 30 à 2 min ; accroche très choquante ; ne jamais dire « reste jusqu'à la fin ».
- Voix Piper « Tom A » (réglages dans voice.py), pauses aux virgules et aux points.
- Musique de fond différente à chaque vidéo, à peine audible (24 dB sous la voix).
- Montage rapide, cartes 2D/3D, scènes 3D remplies, bruitages calés sur les mots.
- Aucun texte à l'écran hors du contenu de la vidéo. Pas d'images choquantes.
- TikTok via Buffer, étiquette IA activée, créneaux 7h30 / 13h / 19h (Paris).

Fichiers : script.json {slug, caption, scenes:[[id, texte]]}, syntaxe {affiché|prononcé}.
scene.js contient les scènes, les plans (CUT) et les bruitages (ev) liés aux mots : à adapter à chaque sujet.
