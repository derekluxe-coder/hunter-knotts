from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(r"C:\users\derek\hunter-knotts")
im=Image.open(ROOT/"scratch"/"rt33_cap_a.jpg").convert("L")
box=(775,2745,1105,2818)
PAD=45
ctx=(box[0]-PAD,box[1]-PAD,box[2]+PAD,box[3]+PAD)
c=im.crop(ctx).convert("RGB")
d=ImageDraw.Draw(c)
d.rectangle([PAD,PAD,PAD+(box[2]-box[0]),PAD+(box[3]-box[1])],outline=(255,0,0),width=2)
c=c.resize((c.width*3,c.height*3),Image.LANCZOS)
c.save(ROOT/"scratch"/"_skeptic_c12"/"ctx_v2_modoc.png")
print("ctx saved",c.size,"red box = the v2_modoc cut")
# also the card as the cutter saved it
card=im.crop(box); card=card.resize((card.width*4,card.height*4),Image.LANCZOS)
card.save(ROOT/"scratch"/"_skeptic_c12"/"card_v2_modoc.png"); print("card",card.size)
