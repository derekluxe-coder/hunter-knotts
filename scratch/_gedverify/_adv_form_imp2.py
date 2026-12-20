p=r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged'
import traceback
try:
    from gedcom.parser import Parser
    g=Parser(); g.parse_file(p, False)
    els=g.get_element_list()
    objs=[e for e in els if e.get_tag()=='OBJE']
    print('python-gedcom: parsed OK, elements=%d OBJE=%d'%(len(els),len(objs)))
    for o in objs[:1]:
        print('   children tags:',[c.get_tag() for c in o.get_child_elements()])
except Exception as e:
    print('python-gedcom RAISED:',type(e).__name__,e); traceback.print_exc()
try:
    import gedcom as gp
    d=gp.parse(p)
    print('gedcompy: parsed OK, root children=%d'%len(d.element_list) if hasattr(d,'element_list') else 'gedcompy OK')
except Exception as e:
    print('gedcompy RAISED:',type(e).__name__,e)
