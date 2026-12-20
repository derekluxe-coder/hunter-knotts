# -*- coding: utf-8 -*-
import json, io, re, sys
sys.stdout.reconfigure(encoding='utf-8')
ged = io.open('record/hunter-knotts.ged', encoding='utf-8-sig').read().split('\n')
print("[A] does @P0130@ appear anywhere else in the file?")
for i,l in enumerate(ged):
    if 'P0130' in l: print("   %d| %s" % (i+1,l))
print("[B] does @P0157@ appear anywhere else?")
for i,l in enumerate(ged):
    if 'P0157' in l: print("   %d| %s" % (i+1,l))

# every INDI with a female given name published SEX M, and vice versa (crude sanity sweep)
F = set("Anna Maria Margaretha Margarethe Catharina Katharina Barbara Eva Elisabeth Kunigunde Cunigunda Dorothea Magdalena Agnes Apollonia Ursula Sophia Rosina Walburga Theresia Anastasia".split())
M = set("Johannes Joannes Nicolaus Caspar Casparus Kaspar Georg Georgius Michael Michel Adam Adamus Valentin Valtin Peter Petrus Leonardus Leonhard Andreas Jacob Jakob Philipp Lorenz Laurentius Sebastian Friedrich Wilhelm Heinrich Konrad Martin Thomas Paul Anton Franz Karl Carl Christoph Hans Matthaeus Matthias Stephan Bernhard Joseph Josephus".split())
cur=None; name=None; bad=[]
for i,l in enumerate(ged):
    if l.startswith('0 @') and l.endswith('INDI'): cur=l.split('@')[1]; name=None; nline=None
    elif l.startswith('1 NAME '): name=l[7:]; nline=i+1
    elif l.startswith('1 SEX ') and name:
        s=l[6:].strip()
        g=re.sub(r'/.*?/','',name).strip().split()
        g=[w for w in g if w.strip(',')]
        first=g[0].strip(',') if g else ''
        if first in F and s=='M': bad.append((cur,nline,name,i+1,s,'female-name published M'))
        if first in M and s=='F': bad.append((cur,nline,name,i+1,s,'male-name published F'))
print("\n[C] every INDI whose first given name is unambiguously one sex but SEX says the other:")
for b in bad: print("   %s  NAME line %d %r  SEX line %d = %s  (%s)" % (b[0],b[1],b[2],b[3],b[4],b[5]))
print("   total mismatches: %d out of %d SEX lines" % (len(bad), sum(1 for l in ged if l.startswith('1 SEX '))))
