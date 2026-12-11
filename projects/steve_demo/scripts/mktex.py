from PIL import Image
import random
random.seed(7)
def hx(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def jit(c,a=8): d=random.randint(-a,a); return tuple(max(0,min(255,v+d)) for v in c)+(255,)
W,H=64,32
im=Image.new('RGBA',(W,H),(0,0,0,0)); P=im.load()
def fill(x0,y0,w,h,col,a=7):
    for y in range(y0,y0+h):
        for x in range(x0,x0+w): P[x,y]=jit(hx(col),a)
HAIR='#4a2f1d'; SKIN='#e3a97c'; HOOD='#e8742a'; HOODD='#c85a18'; PANT='#2e3a5c'; SHOE='#5a5a5e'
# head faces 8x8: top(8,0) bottom(16,0) right(0,8) front(8,8) left(16,8) back(24,8)
fill(8,0,8,8,HAIR); fill(16,0,8,8,SKIN)
for fx in (0,16): fill(fx,8,8,8,SKIN); fill(fx,8,8,3,HAIR)
fill(24,8,8,8,HAIR); fill(24,14,8,2,SKIN)
# right side: back column hair
for y in range(8,14): P[0,y]=jit(hx(HAIR)); P[23,y]=jit(hx(HAIR))
fill(8,8,8,8,SKIN); fill(8,8,8,2,HAIR); P[8,10]=jit(hx(HAIR)); P[15,10]=jit(hx(HAIR))
for x in (9,13): P[x,12]=(255,255,255,255); P[x+1,12]=(40,70,140,255)
for x in (10,11,12,13): P[x,13]=jit(hx('#c98a62'),3)  # cheek/nose shade line
P[11,14]=(150,80,60,255); P[12,14]=(150,80,60,255)
# body: top(20,16 8x4) bottom(28,16) right(16,20 4x12) front(20,20 8x12) left(28,20) back(32,20 8x12)
fill(20,16,8,4,HOOD); fill(28,16,8,4,PANT)
for x0,w in ((16,4),(20,8),(28,4),(32,8)):
    fill(x0,20,w,9,HOOD); fill(x0,29,w,3,PANT); fill(x0,28,w,1,HOODD,3)
# hoodie details front: zip + pocket + strings
for y in range(21,28): P[23,y]=jit(hx('#f2f2f2'),3); P[24,y]=jit(hx('#f2f2f2'),3)
fill(21,25,6,2,HOODD,4); P[22,21]=(250,250,250,255); P[25,21]=(250,250,250,255); P[22,22]=(250,250,250,255); P[25,22]=(250,250,250,255)
fill(32,20,8,3,HOODD,4)  # hood on back
# arms: top(44,16 4x4) bottom(48,16) right(40,20 4x12) front(44,20) left(48,20) back(52,20)
fill(44,16,4,4,HOOD); fill(48,16,4,4,SKIN)
for x0 in (40,44,48,52): fill(x0,20,4,9,HOOD); fill(x0,28,4,1,HOODD,3); fill(x0,29,4,3,SKIN)
# legs: top(4,16) bottom(8,16) right(0,20) front(4,20) left(8,20) back(12,20)
fill(4,16,4,4,PANT); fill(8,16,4,4,SHOE)
for x0 in (0,4,8,12): fill(x0,20,4,10,PANT); fill(x0,30,4,2,SHOE)
im.resize((256,128),Image.NEAREST).save('tex/skin.png')
def tile(name,cols,n=16,holes=0.0):
    t=Image.new('RGBA',(n,n)); q=t.load()
    for y in range(n):
        for x in range(n):
            c=hx(random.choice(cols)); q[x,y]=jit(c,10) if random.random()>=holes else (0,0,0,0)
    t.resize((n*8,n*8),Image.NEAREST).save('tex/'+name)
tile('grass.png',['#5fa83a','#6cb845','#4f9530','#78c24f'])
tile('leaves.png',['#3f8a2a','#4c9c33','#2f7322','#5aaa3c'],holes=0.18)
# wood bark: vertical stripes
t=Image.new('RGBA',(16,16)); q=t.load()
for x in range(16):
    base=random.choice(['#6b4a2b','#5a3d22','#7a5634'])
    for y in range(16): q[x,y]=jit(hx(base),8)
t.resize((128,128),Image.NEAREST).save('tex/wood.png')
