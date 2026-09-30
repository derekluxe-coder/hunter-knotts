"""Session s0930c, same registered frame (media/396), entry 2 of the spread (a Nov 1813 marriage whose bride
the family book lists as child 3 of the Caspar household): the bride's name and status, her parents'
cell (the only same-document second writing of the Caspar Brunner wife's name that the first entry's
cell left unresolved), and the date cell. Geometry checked on preview/e2_view.jpg. Same control as
targets_mr.py (outside all three regions)."""
from targets_mr import IMG, SCRIPT, Q_LINES, Q_COLS, CTRL
TARGETS = [
    {"id": "mr396-e2-date",  "region": (1160, 650, 290, 110), "scale": 3, "pad": 12, "q": Q_LINES},
    {"id": "mr396-e2-b-a",   "region": (1470, 655, 390, 165), "scale": 3, "pad": 12, "q": Q_COLS},
    {"id": "mr396-e2-b-par", "region": (1850, 650, 195, 175), "scale": 3, "pad": 12, "q": Q_LINES},
]
