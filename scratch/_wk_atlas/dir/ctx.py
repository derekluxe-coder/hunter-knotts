import re,io,sys
t=io.open(sys.argv[1],encoding='utf-8',errors='replace').read()
for pat in sys.argv[2:]:
    print('\n============',pat)
    for m in re.finditer(pat,t):
        print('  >>',re.sub(r'\s+',' ',t[max(0,m.start()-900):m.start()+400]))
        print()
