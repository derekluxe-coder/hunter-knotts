for f in ['deploy/main/index.html','deploy/share/index.html']:
    h=open(f,encoding='utf-8').read()
    idx=h.find('var SIBS=')
    line=h[:idx].count('\n')+1
    print(f,'line',line)
    print(repr(h[idx:idx+140]))
    # count how many times 'class="card' appears in the draw template
    print('  count of \'class=\"card\' in file:', h.count('class="card'))
