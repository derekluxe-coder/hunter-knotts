"""Session s0930c: the German batch continued - job 0 of the 294d68b4 hand-off, step 2 of 2.
Blind two-family reads of ONE entry of the Mechenried marriage register, media/396 (Matricula
03160 frame 07_0027, pp.105-106): the LAST entry of the spread, which runs across both pages,
plus the p.105 year heading above the 1814 entries and both pages' column-heading rows (which
say which column is the parents' column). Geometry checked by the registrar on
scratch/_s0930c/preview/ (entry_left/entry_right with x ticks, yearhead, head_left/right).
Regions are native px of the registered image; the engine pads them (pad kept small so the
previous entry's last strokes stay out as far as possible)."""
IMG = "deploy/main/media/396_Mechenried_marriages_pp105-106_1813-1814_frame07_0027.jpg"
SCRIPT = ("an early-19th-century German parish hand (Kurrent and Latin-script letter forms; "
          "Latin and German words) in a handwritten parish register ruled into columns")
Q_LINES = ("Transcribe every handwritten word and number in this image exactly as written, line by "
           "line, keeping the line breaks. Keep abbreviations exactly as written; do not expand them. "
           "If writing is cut by an edge of the image, transcribe what is visible and say it is cut. "
           "Mark any letter or digit you cannot resolve with [?] and give the alternatives you see in "
           "brackets. Do not guess whole words.")
Q_COLS = ("This image holds handwritten writing in several ruled columns. Transcribe every handwritten "
          "word and number exactly as written, column by column from left to right, keeping each column "
          "separate (label them column 1, column 2, ...) and keeping the line breaks inside each column. "
          "Keep abbreviations exactly as written; do not expand them. If writing is cut by an edge of the "
          "image, transcribe what is visible and say it is cut. Mark any letter or digit you cannot "
          "resolve with [?] and give the alternatives you see in brackets. Do not guess whole words.")
# control: a surname from an EARLIER entry on p.105, same hand, clean and isolated (eye-checked,
# preview/ctrl_bohm.jpg). Not 'solutus': _norm strips the long s, so a reader writing it as
# written would be voided falsely. Outside every target below.
CTRL = {"name": "b", "region": (262, 700, 165, 75), "pad": 8, "expect": "Böhm"}
TARGETS = [
    {"id": "mr396-head-l", "region": (100, 150, 1380, 260),  "scale": 2, "pad": 12, "q": Q_COLS},
    {"id": "mr396-head-r", "region": (1460, 150, 1440, 260), "scale": 2, "pad": 12, "q": Q_COLS},
    {"id": "mr396-year",   "region": (125, 795, 130, 60),    "scale": 3, "pad": 10, "q": Q_LINES},
    {"id": "mr396-g-a",    "region": (90, 2425, 580, 185),   "scale": 3, "pad": 12, "q": Q_COLS},
    {"id": "mr396-g-par",  "region": (660, 2425, 220, 185),  "scale": 3, "pad": 12, "q": Q_LINES},
    {"id": "mr396-g-b",    "region": (870, 2425, 610, 185),  "scale": 3, "pad": 12, "q": Q_COLS},
    {"id": "mr396-b-a",    "region": (1470, 2425, 400, 190), "scale": 3, "pad": 12, "q": Q_COLS},
    {"id": "mr396-b-par",  "region": (1860, 2425, 215, 190), "scale": 3, "pad": 12, "q": Q_LINES},
    {"id": "mr396-b-b",    "region": (2065, 2425, 810, 190), "scale": 3, "pad": 12, "q": Q_COLS},
]
