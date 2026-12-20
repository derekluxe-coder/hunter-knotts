"""Batch 1 of Derek's 30 Sep re-check order (his words): "Re-check every record item that depends
only on a claude-sonnet reading, using the approved readers only (not Sonnet)." Events E0233,
E0235, E0236. Regions are native px of the REGISTERED image; the engine pads them. Questions are
open-form: they name no person, date or place (rule 26a); the old Sonnet-era questions pre-stated
answers ("Expected from the index: ...", "surname begins B-r-e-u") and are NOT reused."""
Q_ENTRY = ("This image is part of a handwritten parish marriage register (Latin text, German "
           "names). Transcribe every entry that lies wholly or mostly inside the image, line by "
           "line, exactly as written, including any date or place written in the left margin "
           "beside it and any heading line above it. Keep the original spelling, capitals and "
           "abbreviations; do not expand or normalize names. Mark any letter or digit you cannot "
           "resolve with [?] and give the alternatives you see in brackets, e.g. [a/o]. Do not "
           "guess whole words. If a line is cut by an edge of the image, transcribe what is "
           "visible and say it is cut.")
Q_HEADS = ("This image is part of a handwritten parish register. Do NOT transcribe the entry "
           "texts. List, from top to bottom, every heading line (for example a month name or a "
           "year line) and every date or place written in the left margin, exactly as written, "
           "one per output line, in the order they appear. Mark any character you cannot "
           "resolve with [?] and give alternatives in brackets. If there is no heading or margin "
           "writing, say so.")
Q_ROWS = ("This image is a strip of a printed census population schedule filled in by hand. It "
          "shows several complete handwritten rows. Its columns, left to right, are: name; "
          "relationship to head; color or race; sex; month of birth; year of birth; age at last "
          "birthday; marital status; number of years married; mother of how many children; "
          "number of those children living; place of birth of this person. Transcribe every "
          "row from top to bottom, one output line per row, separating the columns with ' | ' "
          "and writing '-' for an empty cell. Keep the spelling and abbreviations as written. "
          "Mark any character you cannot resolve with [?] and give alternatives in brackets. If "
          "a row is cut by the top or bottom edge, say so.")
M301 = "deploy/main/media/301_Mechenried_marriages_1718-19_03159_04_0021.jpg"
M303 = "deploy/main/media/303_Mechenried_marriages_1720-21_03159_04_0022.jpg"
M304 = "deploy/main/media/304_Mechenried_marriages_1721-22_03159_04_0023.jpg"
M294 = "deploy/main/media/294_Stephens_1900_census_Harry_Rebecca_May_HarryN_NewAlbany.jpg"
SCRIPT_DE = "an early-18th-century parish hand (Latin text with German names, Kurrent and Latin-script letter forms)"
SCRIPT_US = "a late-19th-century American census enumerator's handwriting on a printed form"
CTRL = {
    "m301": {"name": "f", "image": M301, "region": (728, 648, 270, 100), "pad": 6, "expect": "Februarius"},
    "m303": {"name": "j", "image": M303, "region": (722, 205, 265, 80),  "pad": 8, "expect": "Januarius"},
    "m304": {"name": "n", "image": M304, "region": (2025, 148, 265, 88),  "pad": 6, "expect": "November"},
    "m294": {"name": "k", "image": M294, "region": (1635, 928, 175, 68),  "pad": 6, "expect": "Kentucky"},
}
TARGETS = [
    # E0233 - the entry itself, and the page headings its year rests on (record: "Year 1718 by register structure")
    {"id": "b1-e0233-entry", "event": "E0233", "img": M301, "ctrl": "m301", "region": (130, 1790, 1355, 505), "scale": 2, "pad": 12, "q": Q_ENTRY, "script": SCRIPT_DE},
    {"id": "b1-e0233-ltop",  "event": "E0233", "img": M301, "ctrl": "m301", "region": (100, 140, 1380, 150),  "scale": 2, "pad": 10, "q": Q_HEADS, "script": SCRIPT_DE},
    {"id": "b1-e0233-rhead", "event": "E0233", "img": M301, "ctrl": "m301", "region": (1500, 140, 1510, 1085), "scale": 1, "pad": 10, "q": Q_HEADS, "script": SCRIPT_DE},
    # E0235 - its three items
    {"id": "b1-e0235-may21", "event": "E0235", "img": M304, "ctrl": "m304", "region": (95, 420, 1365, 615),  "scale": 2, "pad": 12, "q": Q_ENTRY, "script": SCRIPT_DE},
    {"id": "b1-e0235-sep29", "event": "E0235", "img": M304, "ctrl": "m304", "region": (60, 1998, 1400, 420), "scale": 2, "pad": 10, "q": Q_ENTRY, "script": SCRIPT_DE},
    {"id": "b1-e0235-may20", "event": "E0235", "img": M303, "ctrl": "m303", "region": (95, 650, 1385, 530),  "scale": 2, "pad": 12, "q": Q_ENTRY, "script": SCRIPT_DE},
    # E0236 - the 1900 census rows 21-24, name through place of birth
    {"id": "b1-e0236-rows",  "event": "E0236", "img": M294, "ctrl": "m294", "region": (398, 1990, 1428, 195), "scale": 2, "pad": 4, "q": Q_ROWS, "script": SCRIPT_US},
]
