from PIL import Image
import numpy as np

im = Image.open(r'C:/users/derek/hunter-knotts/scratch/calibration/03161_03_0018.jpg')
g = np.asarray(im.convert('L'))
ink = g < 100
x0, y0, w, h = 1500, 800, 1400, 1900
x1, y1 = x0 + w, y0 + h
PX0, PX1, PY0, PY1 = 117, 2959, 158, 2620

top = int(ink[max(y0 - 30, PY0):y0, max(x0, PX0):min(x1, PX1)].sum())
left = int(ink[max(y0, PY0):min(y1, PY1), max(x0 - 30, PX0):x0].sum())
right = int(ink[max(y0, PY0):min(y1, PY1), x1:min(x1 + 30, PX1)].sum())
print("ink in 30px strip outside band, on-page: top", top, "left", left, "right", right)

# same but restricted to on-page columns only (x>=1557, right page)
topR = int(ink[y0 - 30:y0, 1557:2900].sum())
print("top strip restricted to right page x1557-2900:", topR)


def clr_top():
    for d in range(1, 500):
        y = y0 - d
        if y < PY0:
            return None
        if ink[y, max(x0, PX0):min(x1, PX1)].sum() > 0:
            return d - 1


def clr_left():
    for d in range(1, 500):
        x = x0 - d
        if x < PX0:
            return None
        if ink[max(y0, PY0):min(y1, PY1), x].sum() > 0:
            return d - 1


def clr_right():
    for d in range(1, 500):
        x = x1 + d - 1
        if x > PX1:
            return None
        if ink[max(y0, PY0):min(y1, PY1), x].sum() > 0:
            return d - 1


print("clearance px: top", clr_top(), "left", clr_left(), "right", clr_right())
print("band bottom", y1, "page bottom", PY1, "off-page px:", y1 - PY1)
print("band left", x0, "right-page left edge ~1557 -> px of LEFT page inside band:", 1557 - x0)
