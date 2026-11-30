from PIL import Image
import random, math, sys
W,H=480,270
def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def jit(c,n): return tuple(max(0,min(255,v+n)) for v in c)
def layer(): return Image.new('RGBA',(W,H),(0,0,0,0))
random.seed(42)
# ---------- L0 sky ----------
L0=Image.new('RGBA',(W,H)); p=L0.load()
stops=[(0,(38,40,84)),(0.35,(92,70,128)),(0.6,(214,112,110)),(0.78,(250,172,110)),(1.0,(255,214,140))]
def sky(t):
    for i in range(len(stops)-1):
        a,ca=stops[i];b,cb=stops[i+1]
        if a<=t<=b: u=round(((t-a)/(b-a))*4)/4; return lerp(ca,cb,u)
    return stops[-1][1]
for y in range(H):
    for x in range(W): p[x,y]=sky(min(1,y/170+((x+y)%2)*0.012))+(255,)
for _ in range(80):
    x=random.randrange(W); y=random.randrange(0,85); p[x,y]=(255,250,225,255)
sx,sy,s=330,138,30
for y in range(sy-s//2-5,sy+s//2+5):
    for x in range(sx-s//2-5,sx+s//2+5):
        if abs(x-sx)<s//2 and abs(y-sy)<s//2: p[x,y]=((255,246,196) if abs(x-sx)<s//2-3 and abs(y-sy)<s//2-3 else (255,228,150))+(255,)
        else: p[x,y]=lerp(p[x,y],(255,206,140),0.35)+(255,)
# ---------- L1 clouds (own layer so they can drift) ----------
L1=layer(); p=L1.load()
def mcloud(cx,cy,rows,cell=8):
    for j,row in enumerate(rows):
        for i,ch in enumerate(row):
            if ch=='X':
                for y in range(cy+j*4,cy+j*4+4):
                    for x in range(cx+i*cell,cx+(i+1)*cell):
                        if 0<=x<W: p[x,y]=((244,190,192) if j<len(rows)-1 else (204,140,158))+(255,)
mcloud(30,52,["..XXXX...","XXXXXXXX.","XXXXXXXXX"]); mcloud(370,64,[".XXXXX..","XXXXXXXX"]); mcloud(220,92,["XXXX.","XXXXX"])
# ---------- hills helper ----------
def hill(L,base,amp,freq,phase,col,top,step=5):
    p=L.load(); tops=[]
    for x in range(W):
        xs=(x//step)*step
        t=base-amp*math.sin(xs*freq+phase)-amp*0.4*math.sin(xs*freq*2.3+phase*1.7)
        t=int(round(t/step)*step); tops.append(t)
        for y in range(max(0,t),H): p[x,y]=(top if y<t+2 else col)+(255,)
    return tops
# ---------- L2 far hills ----------
L2=layer(); hill(L2,178,10,0.012,1.0,(104,82,128),(132,104,148))
# ---------- L3 mid hills + spruces ----------
L3=layer(); mid=hill(L3,192,9,0.018,2.5,(70,92,96),(96,120,116)); p=L3.load()
def spruce(x,base):
    for r in range(4):
        for i in (-1,0): p[x+i,base-r]=(84,60,40,255)
    yy=base-4
    for w,hh in ((5,3),(4,3),(3,3),(2,3),(1,2)):
        for r in range(hh):
            for i in range(-w,w):
                if 0<=x+i<W: p[x+i,yy-r]=jit((44,76,62),random.choice([0,0,-6,6]))+(255,)
        yy-=hh
for x in list(range(12,160,13))+list(range(404,476,12)): spruce(x,mid[min(W-1,x)]-1)
# ---------- L4 near hill: cabin, oaks, path, wheat ----------
L4=layer(); near=hill(L4,212,7,0.02,0.3,(76,124,70),(112,166,84)); p=L4.load()
def oak(x,base):
    for r in range(10):
        for i in range(-1,2): p[x+i,base-r]=((102,80,50) if i else (82,62,38))+(255,)
    for (w,y0,y1) in((10,-22,-10),(6,-26,-22)):
        for y in range(base+y0,base+y1):
            for i in range(-w,w): p[x+i,y]=jit((62,124,52),random.choice([0,-10,8,0]))+(255,)
oak(200,near[200]); oak(456,near[456])
cx,base=110,near[110]
for y in range(base-4,base):
    for x in range(cx-20,cx+20): p[x,y]=jit((128,128,130),random.choice([0,-14,10]))+(255,)
for y in range(base-24,base-4):
    for x in range(cx-20,cx+20):
        if x<cx-16 or x>=cx+16: c=(98,76,48) if x%2 else (78,60,38)
        else:
            c=(170,128,80)
            if (y-base)%5==0: c=(128,94,58)
            if ((y-base)//5)%2==0 and (x-cx)%10==0: c=(128,94,58)
            if ((y-base)//5)%2==1 and (x-cx)%10==5: c=(128,94,58)
        p[x,y]=c+(255,)
for i in range(5):
    for y in range(base-24-(i+1)*4,base-24-i*4):
        for x in range(cx-24+i*5,cx+24-i*5): p[x,y]=((86,56,38) if y%4 else (64,40,28))+(255,)
for y in range(base-48,base-30):
    for x in range(cx+8,cx+14): p[x,y]=jit((120,120,124),random.choice([0,-12,8]))+(255,)
for wx in (cx-13,cx+6):
    for y in range(base-18,base-10):
        for x in range(wx,wx+8):
            p[x,y]=((88,64,44) if x in(wx,wx+7) or y in(base-18,base-11) or x==wx+3 or y==base-15 else (255,206,110))+(255,)
for y in range(base-14,base-4):
    for x in range(cx-3,cx+4): p[x,y]=((120,86,52) if x not in(cx-3,cx+3) else (86,60,36))+(255,)
for y in range(base,base+10):
    for x in range(cx-32,cx+32): p[x,y]=lerp(p[x,y],(255,200,110),0.16*(1-(y-base)/10))+(255,)
for i in range(5):
    x=cx+10+(i%2)*3; y=base-52-i*6
    for yy in range(y,y+4):
        for xx in range(x,x+4): p[xx,yy]=(222,216,224,int(170-i*28))
for y in range(base,H):
    w=4+(y-base)//3; x0=((cx+int((y-base)*0.9))//3)*3
    for x in range(x0-w,x0+w):
        if 0<=x<W: p[x,y]=((176,140,96) if (x//3+y//3)%2 else (158,124,84))+(255,)
# --- wheat field: solid golden mass, ragged wind-blown top, shading & heads ---
fx0,fx1=262,452
wr=random.Random(7)
FBASE=max(near[fx0:fx1])+6
tops={}
for x in range(fx0,fx1):
    edge=min(x-fx0,fx1-x)/18.0; taper=min(1,edge)**0.7
    wave=2*math.sin(x*0.21)+1.2*math.sin(x*0.57+1)
    hgt=int((12+wave+wr.randint(0,2))*taper)
    t=FBASE  # one flat baseline for the whole field
    for k in range(hgt+14):
        y=t-k
        if y<0 or y>=H: continue
        depth=k/(hgt+14)
        if k>=hgt+11: c=(252,226,140)          # bright heads
        elif k>=hgt+8: c=(240,200,96)
        elif depth>0.25: c=(222,180,78) if (x%3) else (204,160,64)   # stalk striations
        else: c=(176,138,56) if (x%3) else (158,122,48)              # shadowed base
        p[x,y]=c+(255,)
    tops[x]=t-(hgt+14)
# scattered seed-head sparkle and a few darker gaps for texture
for _ in range(220):
    x=wr.randrange(fx0+6,fx1-6); y=tops[x]+wr.randint(1,4)
    if 0<=y<H: p[x,y]=(255,236,160,255)
for _ in range(120):
    x=wr.randrange(fx0+6,fx1-6); y=tops[x]+wr.randint(6,18)
    if 0<=y<H: p[x,y]=(186,144,58,255)
# grass fringe over the field base
for x in range(fx0-2,fx1+2):
    t=FBASE
    for k in range(wr.randint(1,4)):
        y=t-k
        if 0<=y<H: p[x,y]=((96,150,70) if k else (76,124,70))+(255,)
# ---------- L5 foreground grass + flowers + fireflies ----------
L5=layer(); hill(L5,250,5,0.03,1.3,(52,98,58),(76,134,66)); p=L5.load()
for _ in range(90):
    x=random.randrange(W-2); y=random.randrange(240,H-2)
    c=random.choice([(220,40,40),(250,220,50),(80,110,230),(250,250,250)])
    p[x,y]=c+(255,); p[x+1,y]=c+(255,); p[x,y+1]=(60,120,44,255)
L6=layer(); p=L6.load()
for _ in range(24):
    x=random.randrange(20,W-20); y=random.randrange(150,240)
    for yy in range(y,y+2):
        for xx in range(x,x+2): p[xx,yy]=(255,248,170,255)
layers=[L0,L1,L2,L3,L4,L5,L6]
names=['0_sky','1_clouds','2_far_hills','3_mid_hills','4_homestead','5_foreground','6_fireflies']
for L,n in zip(layers,names): L.resize((1920,1080),Image.NEAREST).save(f'layers/{n}.png')
comp=layers[0].copy()
for L in layers[1:]: comp.alpha_composite(L)
big=comp.resize((1920,1080),Image.NEAREST)
logo=Image.open('logo_luigi_custom.png'); s=logo.resize((logo.width*3//4,logo.height*3//4),Image.NEAREST)
big.alpha_composite(s,((1920-s.width)//2,40)); big.convert('RGB').resize((1280,720)).save('preview5.png')
# zoomed crop of wheat for checking
comp.crop((250,190,480,250)).resize((920,240),Image.NEAREST).save('wheat_zoom.png')
