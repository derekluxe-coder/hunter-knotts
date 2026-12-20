import gedcom.parser as P
print([n for n in dir(P) if 'arse' in n.lower()])
import gedcom
print([n for n in dir(gedcom) if not n.startswith('_')][:30])
