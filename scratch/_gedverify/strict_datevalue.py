# GEDCOM 5.5.1 DATE_VALUE grammar, strict:
#   DATE_VALUE := [<DATE>|<DATE_PERIOD>|<DATE_RANGE>|<DATE_APPROXIMATED>
#                  |INT <DATE> (<DATE_PHRASE>)|(<DATE_PHRASE>)]
#   DATE_RANGE := [ BEF <DATE> | AFT <DATE> | BET <DATE> AND <DATE> ]
#   DATE_GREG  := [<YEAR_GREG>|<MONTH> <YEAR_GREG>|<DAY> <MONTH> <YEAR_GREG>]
#   YEAR_GREG  := [<NUMBER> | <NUMBER>/<DIGIT><DIGIT>]  <- slash is INFIX only (dual year)
import re

MON = r'(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)'
YEAR = r'\d{1,4}(?:/\d{2})?'
D = r'(?:(?:\d{1,2} )?' + MON + r' )?' + YEAR
DV = re.compile(
    '^(?:' + D
    + '|BEF ' + D + '|AFT ' + D + '|BET ' + D + ' AND ' + D
    + '|ABT ' + D + '|CAL ' + D + '|EST ' + D
    + '|FROM ' + D + '(?: TO ' + D + ')?|TO ' + D
    + r'|INT ' + D + r' \(.*\)'
    + r'|\(.*\)'
    + ')$')

for t in ['/1776', 'BEF 1776', '1775/76', '1776', 'BET 1891 AND 1893', 'ABT 1955']:
    print("  %-20r strict 5.5.1 DATE_VALUE? %s" % (t, bool(DV.match(t))))
