import re
ft = open('scratch/_s22/_adv_loc_fulltext.txt', encoding='utf-8').read()
i = ft.find('Pensions')
print('index of "Pensions":', i)
print('=' * 70)
print(ft[max(0, i - 1500): i + 900])
print('=' * 70)
j = ft.find('Enos Hutson')
print('chars from headline to Enos Hutson:', j - i)
print('=' * 70)
print('Washington occurrences:')
for m in re.finditer('Washington', ft):
    print(' ', m.start(), repr(ft[m.start()-60:m.start()+80]))
