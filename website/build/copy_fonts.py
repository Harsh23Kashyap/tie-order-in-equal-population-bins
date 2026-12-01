"""Copy the two latin woff2 files and their unmodified OFL texts from the Fontsource packages into public/fonts."""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = os.path.join(HERE, "..", "node_modules", "@fontsource-variable")
OUT = os.path.join(HERE, "..", "public", "fonts")
FILES = [
    ("archivo/files/archivo-latin-wdth-normal.woff2", "archivo-latin-wdth-normal.woff2"),
    ("archivo/LICENSE", "LICENSE-Archivo"),
    ("public-sans/files/public-sans-latin-wght-normal.woff2", "public-sans-latin-wght-normal.woff2"),
    ("public-sans/LICENSE", "LICENSE-PublicSans"),
]

os.makedirs(OUT, exist_ok=True)
for src, dest in FILES:
    shutil.copyfile(os.path.join(MODULES, src), os.path.join(OUT, dest))
print("copied", len(FILES), "font files to public/fonts")
