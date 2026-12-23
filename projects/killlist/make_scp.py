from PIL import Image, ImageDraw, ImageFont, ImageFilter
P='/home/user/House/projects/'
F='/home/user/House/tools/fonts/LilitaOne.ttf'
def f(s): return ImageFont.truetype(F,s)
W,H=1080,1080
im=Image.new('RGB',(W,H),(12,12,16)); d=ImageDraw.Draw(im)
g=Image.new('L',(W,H),0); ImageDraw.Draw(g).ellipse((-200,-420,W+200,520),fill=150); g=g.filter(ImageFilter.GaussianBlur(120))
im.paste(Image.new('RGB',(W,H),(120,8,12)),(0,0),g)
# hazard stripes along bottom
for i in range(-2,40):
    d.polygon([(i*40,H),(i*40+20,H),(i*40+44,H-24),(i*40+24,H-24)],fill=(255,200,40))
j=Image.open(P+'jasontoby/Claude/design_sheet.jpg').crop((805,975,1195,1365)).resize((300,300))
m=Image.new('L',(300,300),0); ImageDraw.Draw(m).ellipse((0,0,299,299),fill=255)
d.ellipse((34,14,346,326),fill=(200,20,25)); im.paste(j,(40,20),m)
def txt(xy,s,fo,fill,anchor='la',sw=6): d.text(xy,s,font=fo,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=(0,0,0))
txt((370,60),"JASON vs",f(92),(255,255,255))
txt((370,150),"THE SCPs",f(118),(230,30,35))
txt((374,282),"1 down. Who's next?",f(44),(255,214,64),sw=4)
scps=[('SCP-096','The Shy Guy'),('SCP-173','The Statue'),('SCP-049','Plague Doctor'),('SCP-106','Old Man'),
      ('SCP-682','Hard-to-Destroy'),('SCP-939','Many Voices'),('SCP-035','Possessive Mask'),('SCP-3008','Endless Store')]
cw,ch=240,330; gx=(W-4*cw)//5; top=360
for i,(num,nick) in enumerate(scps):
    r,c=divmod(i,4); x=gx+c*(cw+gx); y=top+r*(ch+22)
    d.rounded_rectangle((x-4,y-4,x+cw+4,y+ch+4),18,fill=(0,0,0))
    if i==0:
        p=Image.open(P+'jason096/Claude/cast_sheet.jpg').crop((725,1200,1075,1550)).resize((cw,cw)); im.paste(p,(x,y))
        ov=Image.new('RGBA',(cw,cw),(0,0,0,0)); od=ImageDraw.Draw(ov)
        for a,b in [((18,18),(cw-18,cw-18)),((cw-18,18),(18,cw-18))]:
            od.line([a,b],fill=(0,0,0,150),width=16); od.line([a,b],fill=(230,25,30,175),width=9)
        im.paste(ov,(x,y),ov)
        st=Image.new('RGBA',(cw,90),(0,0,0,0)); sd=ImageDraw.Draw(st)
        sd.rounded_rectangle((20,10,cw-20,80),10,outline=(230,25,30),width=6)
        sd.text((cw//2,46),'DEFEATED',font=f(40),fill=(230,25,30),anchor='mm',stroke_width=3,stroke_fill=(0,0,0))
        st=st.rotate(14,expand=True,resample=Image.BICUBIC); im.paste(st,(x+cw//2-st.width//2,y+cw//2-st.height//2),st)
        d.rectangle((x,y+cw,x+cw,y+ch),fill=(30,22,28))
        txt((x+cw//2,y+cw+28),num,f(32),(255,255,255),'mm',4)
        txt((x+cw//2,y+cw+66),'DEFEATED',f(28),(230,40,45),'mm',3)
    else:
        d.rectangle((x,y,x+cw,y+cw),fill=(34,34,40))
        for k in range(0,cw,24): d.line([(x,y+k),(x+cw,y+k)],fill=(40,40,48),width=2)
        txt((x+cw//2,y+cw//2-6),'?',f(170),(255,214,64),'mm',8)
        d.rectangle((x,y+cw,x+cw,y+ch),fill=(30,22,28))
        txt((x+cw//2,y+cw+28),num,f(32),(255,255,255),'mm',4)
        txt((x+cw//2,y+cw+66),nick,f(25 if len(nick)<13 else 21),(255,214,64),'mm',3)
im.save(P+'killlist/jason_vs_scps.png'); im.save(P+'killlist/jason_vs_scps.jpg',quality=93)
