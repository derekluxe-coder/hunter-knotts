from gedcom.parser import Parser
p=Parser(); p.parse_file(r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged", False)
objs=files=0
def walk(e):
    global objs,files
    for c in e.get_child_elements():
        if c.get_tag()=="OBJE": objs+=1
        if c.get_tag()=="FILE": files+=1
        walk(c)
for e in p.get_root_child_elements(): walk(e)
print("python-gedcom recovered: OBJE=%d FILE=%d  (shipped 300/300)" % (objs,files))
