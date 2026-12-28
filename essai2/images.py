import sys, json, runpy
# Même recette que essai/images.py, avec une autre liste.
src = open("essai/images.py").read().replace('json.load(open("essai/essai.json"))["images"][i]', 'json.load(open("essai2/images.json"))[i]').replace("2900 + i", "3900 + i")
exec(src)
