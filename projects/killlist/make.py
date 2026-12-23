from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import random
P='/home/user/House/projects/'
F='/home/user/House/tools/fonts/LilitaOne.ttf'
def f(s): return ImageFont.truetype(F,s)
kills=[('THE WENDIGO','jasonwendigo/Claude/cast_sheet.jpg',(1080,1150,1350,1420)),
 ('SCP-096','jason096/Claude/cast_sheet.jpg',(725,1200,1075,1550)),
 ('JEFF THE KILLER','jasonjeff/Claude/cast_sheet.jpg',(385,975,705,1295)),
 ('SIREN HEAD','jasonsiren/Claude/design_sheet.jpg',(1040,165,1350,475)),
 ('THE SKINWALKER','jasonskin/Claude/design_sheet_v2.jpg',(0,950,265,1215)),
 ('THE RAKE','jasonrake/Claude/design_sheet.jpg',(415,1005,775,1365)),
 ('TICCI TOBY','jasontoby/Claude/design_sheet.jpg',(20,1010,380,1370))]
W,H=1080,1080
im=Image.new('RGB',(W,H),(14,10,16)); d=ImageDraw.Draw(im)
# blood-red radial glow
g=Image.new('L',(W,H),0); ImageDraw.Draw(g).ellipse((-200,-420,W+200,520),fill=150); g=g.filter(ImageFilter.GaussianBlur(120))
im.paste(Image.new('RGB',(W,H),(120,8,12)),(0,0),g)
# Jason header portrait
j=Image.open(P+'jasontoby/Claude/design_sheet.jpg').crop((805,975,1195,1365)).resize((300,300))
m=Image.new('L',(300,300),0); ImageDraw.Draw(m).ellipse((0,0,299,299),fill=255)
d.ellipse((40-6,20-6,340+6,320+6),fill=(200,20,25)); im.paste(j,(40,20),m)
def txt(xy,s,fo,fill,anchor='la',sw=6):
    d.text(xy,s,font=fo,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=(0,0,0))
txt((370,60),"JASON'S",f(92),(255,255,255))
txt((370,150),"KILL LIST",f(118),(230,30,35))
txt((374,282),"7 monsters. 0 losses.",f(44),(255,214,64),sw=4)
# cards
cw,ch=240,330; gx=(W-4*cw)//5; top=360
for i in range(8):
    r,c=divmod(i,4); x=gx+c*(cw+gx); y=top+r*(ch+24)
    d.rounded_rectangle((x-4,y-4,x+cw+4,y+ch+4),18,fill=(0,0,0))
    if i<7:
        name,src,box=kills[i]
        p=Image.open(P+src).crop(box).resize((cw,cw)); im.paste(p,(x,y))
        d.rounded_rectangle((x,y+cw,x+cw,y+ch),0,fill=(30,22,28))
        # red X
        ov=Image.new('RGBA',(cw,cw),(0,0,0,0)); od=ImageDraw.Draw(ov)
        for a,b in [((18,18),(cw-18,cw-18)),((cw-18,18),(18,cw-18))]:
            od.line([a,b],fill=(0,0,0,150),width=16); od.line([a,b],fill=(230,25,30,175),width=9)
        im.paste(ov,(x,y),ov)
        txt((x+cw//2,y+cw+28),name,f(30 if len(name)<12 else 25),(255,255,255),'mm',4)
        txt((x+cw//2,y+cw+66),(f'#{i+1}  DEFEATED' if name=='SCP-096' else f'#{i+1}  DEAD'),f(28),(230,40,45),'mm',3)
    else:
        d.rectangle((x,y,x+cw,y+ch),fill=(40,30,36))
        txt((x+cw//2,y+cw//2-10),'?',f(200),(255,214,64),'mm',8)
        txt((x+cw//2,y+cw+28),'WHO\'S NEXT?',f(30),(255,255,255),'mm',4)
        txt((x+cw//2,y+cw+66),'#8  COMMENT',f(28),(255,214,64),'mm',3)
im.save(P+'killlist/jason_kill_list.png'); im.convert('RGB').save(P+'killlist/jason_kill_list.jpg',quality=93)
