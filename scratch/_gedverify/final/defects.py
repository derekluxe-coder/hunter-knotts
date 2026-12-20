# -*- coding: utf-8 -*-
import re, json, collections
P='record/hunter-knotts.ged'
lines=open(P,encoding='utf-8').read().split('\n')[:-1]
def L(n): return lines[n-1]
out=[]
# 1. FORM under OBJE/FILE
obje=[i for i,l in enumerate(lines,1) if l=='1 OBJE']
file_=[i for i,l in enumerate(lines,1) if l.startswith('2 FILE ')]
form3=[i for i,l in enumerate(lines,1) if l.startswith('3 FORM')]
form_any=[(i,l) for i,l in enumerate(lines,1) if re.match(r'^\d+ FORM',l)]
print('1 OBJE:',len(obje),' 2 FILE:',len(file_),' 3 FORM:',len(form3),' any FORM:',form_any)
# 2. DATE values
dates=[(i,l[7:]) for i,l in enumerate(lines,1) if l.startswith('2 DATE ')]
hdate=[(i,l) for i,l in enumerate(lines,1) if l.startswith('1 DATE ')]
print('HEAD DATE:',hdate)
DV=re.compile(r'^(?:(?:ABT|EST|CAL|BEF|AFT|FROM|TO) )?(?:\d{1,2} )?(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC )?\d{3,4}(?:/\d{2})?$')
RNG=re.compile(r'^BET .+ AND .+$|^FROM .+ TO .+$')
bad=[(i,v) for i,v in dates if not (DV.match(v) or RNG.match(v))]
print('total 2 DATE:',len(dates),' illegal:',bad)
shapes=collections.Counter(re.sub(r'\d+','N',v) for i,v in dates)
print('date shapes:',dict(shapes))
# 3. NAME slash counts
nm=[(i,l[7:]) for i,l in enumerate(lines,1) if l.startswith('1 NAME ')]
sl=collections.Counter(v.count('/') for i,v in nm)
print('NAME lines:',len(nm),'slash-count histogram:',dict(sl))
print('non-2-slash NAMEs:',[(i,v) for i,v in nm if v.count('/')!=2])
