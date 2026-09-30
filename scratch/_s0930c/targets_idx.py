"""Session s0930c: the German batch continued - job 0 of the 294d68b4 hand-off.
Step 1 of 2: a full blind two-family read of the Mechenried marriage index,
Humprechtshausen letter B, p.99 (media/226, Matricula 03161 frame 02_0024) - a
registered document that has never been transcribed (it was read only for a
Caspar, N010). Four overlapping bands, whole lines, all three columns; every
line lies wholly inside at least one band (checked on scratch/_s0930c/preview/).
Regions are native px of the registered image; the engine pads them."""
IMG = "deploy/main/media/226_Mechenried_MARRIAGE_index_p99_Humprechtshausen_B.jpg"
SCRIPT = ("an early-19th-century German parish hand (Kurrent and Latin-script letter "
          "forms) in a handwritten parish register name index")
Q_INDEX = ("This image holds handwritten lines of a name index. Each line has a written "
           "entry followed, at the right, by two number columns. Transcribe every "
           "handwritten line exactly as written, from top to bottom, one output line per "
           "written line, separating the written entry and each number column with ' | '. "
           "If small writing sits between two lines, transcribe it on its own output line "
           "and mark it (interlinear). If a line is cut by the top or bottom edge of the "
           "image, transcribe what is visible and say it is cut. Mark any letter or digit "
           "you cannot resolve with [?] and give the alternatives you see in brackets. Do "
           "not guess whole words.")
# control: the page heading's last word, same hand, clean and isolated (eye-checked,
# scratch/_s0930c/preview/ctrl_getrauten.jpg); it lies above every band.
CTRL = {"name": "g", "region": (858, 190, 262, 120), "pad": 10, "expect": "Getrauten"}
TARGETS = [
    {"id": "ix226-b1", "region": (150, 380, 1420, 490), "scale": 2, "pad": 20},
    {"id": "ix226-b2", "region": (150, 800, 1420, 500), "scale": 2, "pad": 20},
    {"id": "ix226-b3", "region": (150, 1230, 1420, 550), "scale": 2, "pad": 20},
    {"id": "ix226-b4", "region": (150, 1700, 1420, 420), "scale": 2, "pad": 20},
]
