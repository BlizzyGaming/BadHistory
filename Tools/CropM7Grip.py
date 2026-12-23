from pathlib import Path
src = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_M1911_CloseHold.png")
dst = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_M1911_Crop.png")
try:
    src = Path(SRC)
except NameError:
    pass
try:
    dst = Path(DST)
except NameError:
    pass
try:
    from PIL import Image
    im = Image.open(src)
    w, h = im.size
    crop = im.crop((int(w * 0.38), int(h * 0.28), int(w * 0.62), int(h * 0.72)))
    crop = crop.resize((crop.size[0] * 3, crop.size[1] * 3))
    crop.save(dst)
    print("cropped", dst, crop.size)
except Exception as exc:
    print("crop fail", repr(exc))
