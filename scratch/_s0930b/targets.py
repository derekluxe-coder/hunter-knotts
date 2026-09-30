"""Session s0930b: the rest of Familienbuch Humprechtshausen pp.124-125
(media/395, Matricula 03168 frame 03_0023) - bounded to this ONE registered frame.
Regions are native px of the registered image; the engine pads them."""
IMG = "deploy/main/media/395_Familienbuch_Humprechtshausen_p124-125_frame03_0023.jpg"
SCRIPT = ("an early-19th-century German parish hand (Kurrent and Latin-script letter "
          "forms) written into a printed parish family-book form")
Q_LINES = ("Transcribe every handwritten word in this image exactly as written, line by "
           "line, keeping the line breaks. Mark any letter you cannot resolve with [?] and "
           "give the alternatives you see in brackets. Do not guess whole words.")
Q_GRID = ("This image holds handwritten entries in several ruled columns of a printed form, "
          "on more than one line. Transcribe every handwritten entry exactly as written, "
          "line by line from top to bottom, and within each line column by column from left "
          "to right, separating columns with ' | '. Say which lines or columns are empty. Mark "
          "any letter or digit you cannot resolve with [?] and give the alternatives you see "
          "in brackets. Do not guess whole words.")
Q_COLS = ("This band holds handwritten entries in several columns of a printed form. "
          "Transcribe every handwritten entry exactly as written, column by column from left "
          "to right, keeping each column separate. Mark any letter or digit you cannot resolve "
          "with [?] and give the alternatives you see in brackets. Do not guess whole words.")
# control A = ffeda0d2's control, verbatim spec (upper Hausvater sub-entry label)
CTRL_A = {"name": "a", "region": (648, 678, 154, 69), "expect": "Eltern"}
# control B = the upper Hausmutter's sub-entry label (used where A lies inside the target)
CTRL_B = {"name": "b", "region": (1245, 692, 135, 55), "pad": 12, "expect": "Eltern"}  # eye-checked: clean isolated word, same hand
TARGETS = [
    # lower household, p.125 (children of the household ffeda0d2 read on p.124)
    {"id": "fb125-lower-names", "region": (1700, 975, 430, 215), "scale": 3, "pad": 20, "q": Q_LINES, "ctrl": "A"},
    {"id": "fb125-lower-birth", "region": (2135, 975, 215, 215), "scale": 3, "pad": 20, "q": Q_GRID, "ctrl": "A"},
    {"id": "fb125-lower-cop",   "region": (2490, 975, 570, 215), "scale": 2, "pad": 20, "q": Q_GRID, "ctrl": "A"},
    # upper household, p.124
    {"id": "fb124-upper-hv",    "region": (470, 610, 425, 340), "scale": 3, "pad": 20, "q": Q_LINES, "ctrl": "B"},
    {"id": "fb124-upper-cop",   "region": (925, 610, 175, 90),  "scale": 3, "pad": 20, "q": Q_COLS,  "ctrl": "A"},
    {"id": "fb124-upper-hm",    "region": (1125, 610, 410, 300), "scale": 3, "pad": 20, "q": Q_LINES, "ctrl": "A"},
    # upper household, p.125 (its children)
    {"id": "fb125-upper-names", "region": (1700, 565, 430, 330), "scale": 3, "pad": 20, "q": Q_LINES, "ctrl": "A"},
    {"id": "fb125-upper-birth", "region": (2135, 565, 215, 330), "scale": 3, "pad": 20, "q": Q_GRID, "ctrl": "A"},
    {"id": "fb125-upper-cop",   "region": (2490, 575, 620, 320), "scale": 2, "pad": 20, "q": Q_GRID, "ctrl": "A"},
]
