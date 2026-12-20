import re, json
h = open('deploy/main/index.html', encoding='utf-8').read()
i = h.find('var P = [')
j = h.index('[', i)
arr, off = json.JSONDecoder().raw_decode(h[j:])
end = j + off
print('array ends at', end, 'len', len(arr))
print(h[end:end+3000])
