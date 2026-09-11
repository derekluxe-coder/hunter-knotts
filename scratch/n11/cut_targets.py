from PIL import Image, ImageDraw
SRC="scratch/n11/mary_hunter_will_1857.jpg"
T=[("tA  2975,1535,2045,180",(2975,1535,2045,180),1.0),
   ("tD  2975,1640,2045,130",(2975,1640,2045,130),1.0),
   ("tE  2975,1018,2045,165",(2975,1018,2045,165),1.0),
   ("tF  2975,1955,2045,180",(2975,1955,2045,180),1.0)]
im=Image.open(SRC)
tiles=[]
for lab,(x,y,w,h),s in T:
    c=im.crop((x,y,x+w,y+h))
    c=c.resize((int(c.size[0]*0.8),int(c.size[1]*0.8)),Image.LANCZOS)
    tiles.append((lab,c))
W=max(t.size[0] for _,t in tiles)+20; H=sum(t.size[1]+30 for _,t in tiles)+20
sh=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(sh); y=10
for lab,t in tiles:
    d.text((10,y),lab,fill=(200,0,0)); y+=22
    sh.paste(t,(10,y)); d.rectangle([10,y,10+t.size[0],y+t.size[1]],outline=(0,0,255)); y+=t.size[1]+8
sh.save("scratch/n11/proof_targets.jpg",quality=95); print("ok",sh.size)
