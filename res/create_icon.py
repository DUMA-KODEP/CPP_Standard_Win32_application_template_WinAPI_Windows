from PIL import Image
import sys
import os

SRC = "app-x-ms-dos-executable-icon.png"   # имя входного файла
OUT = "app.ico"        # имя выходного .ico
SIZES = [(16,16),(32,32),(48,48),(256,256)]  # размеры, которые хотим включить

def main():
    if not os.path.isfile(SRC):
        print(f"Source file not found: {SRC}")
        print("Place your 256x256 RGBA PNG in the same folder and name it:", SRC)
        return 2

    img = Image.open(SRC)
    # Приводим к RGBA (если нужно), чтобы сохранить альфу корректно
    if img.mode != "RGBA":
        img = img.convert("RGBA")

    # Pillow сам сделает ресайз при save(..., sizes=...) если указан список
    try:
        img.save(OUT, sizes=SIZES)
        print(f"Saved {OUT} with sizes: {SIZES}")
    except Exception as e:
        print("Failed to save .ico:", e)
        return 3

    return 0

if __name__ == "__main__":
    sys.exit(main())
