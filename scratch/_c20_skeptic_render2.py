import json
h = open('deploy/main/index.html', encoding='utf-8').read()
i = h.find('function draw(){')
print(h[i:i+4000])
