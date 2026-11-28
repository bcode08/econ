import math, json
from PIL import Image
from hero import PAL, FRONT
W,H=20,34
SIDE_HEAD=[
"...........OO.......",
"......OOO.OHHO.OO...",
"....OOHHHOHHHHOHHO..",
"...OHHHHHHHHHHHHHHO.",
"..OHHHLLHHHHHHLLHHHO",
".OHHHHHHHHHHHHHHHHHO",
"OHHhHHHHHhHHHHHHHHHO",
"OHhHHHHHhHHHHHHHhHHO",
"OHHHHHHHHHHHHHHhSSHO",
"OHHHHHHHHHHHhSSSSSSO",
".OHHHHHHHHHhSSSSSSSO",
".OHHHHHHHHOSSSSOOSSO",
"..OHHHHHHOSsOSSSSSSO",
"..OHHHHHHOSSOSSSESSO",
"...OHHHHHHOOSSSSESSO",
"....OHHHHHHSSSSSSSSO",
"....OOHHHHSSSSSSMMSO",
".....OOOHSSSSSSSSOO.",
".......OOOSSSSOO....",
]
BACK_HEAD=[
"............OO......",
".......OOO.OHHO.OO..",
".....OOHHHOHHHHOHHO.",
"...OOHHHHHHHHHHHHHHO",
"..OHHHLLHHHHHHLLHHHO",
".OHHHHHHHHHhHHHHHHHO",
"OHHhHHHHHHhHHHHHHHHO",
"OHhHHHHHHhHHHHHhHHHO",
"OHHHHHHHHHHHhhHHHHHO",
"OHHHhHHHHHHHHHHhHHHO",
".OHHHHHHhHHHHHHHHhHO",
"..OHHHHHHHHhHHHHHHO.",
"..OSOHHHHHHHHHHHHOSO",
"..OSOHHhHHHHHHhHHOSO",
"...OHHHHHHHHHHHHHHO.",
"....OHHHhHHHHHhHHHO.",
"....OOHHHHHHHHHHHOO.",
".....OOSSSSSSSSSOO..",
".......OOOSSSOOO....",
]
BACK_BODY=[
".....OOWWWWWWWWOO...",
"...OOWWOBBBBBBOWWO..",
"..OWWWOBBLLBBBBOWWO.",
"..OWWWOBBBBBBBBOWWO.",
"..OSSOBBbbbbbbBBOSSO",
"..OSSOBBBBBBBBBBOSSO",
"...OSOObBBBBBBbOOSO.",
".....OOOPPPPPOOO....",
]
def grid():
    return [['.']*W for _ in range(H)]
def put(g,x,y,c):
    if 0<=x<W and 0<=y<H: g[y][x]=c
def rect(g,x0,y0,x1,y1,c):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1): put(g,x,y,c)
def paste(g,rows,y0=0):
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if c!='.': put(g,x,y0+y,c)
def outline(g):
    out=[row[:] for row in g]
    for y in range(H):
        for x in range(W):
            if g[y][x]=='.':
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    xx,yy=x+dx,y+dy
                    if 0<=xx<W and 0<=yy<H and g[yy][xx] not in '.O': out[y][x]='O'; break
    return out
def leg(g,hipx,off,lift,col,shoe):
    # 3px wide leg from row 27 to 31, foot on row 32 (33 when planted shadow)
    for r in range(27,32-lift):
        t=(r-27)/4.0; cx=round(hipx+off*t)
        rect(g,cx-1,r,cx+1,r,col)
    fy=32-lift; fx=round(hipx+off)
    rect(g,fx-1,fy,fx+2,fy,shoe)
def arm(g,shx,off,skin,sleeve,line=False):
    for r in range(20,23):
        rect(g,shx,r,shx+1,r,sleeve)
        if line: put(g,shx-1,r,'O'); put(g,shx+2,r,'O')
    for i,r in enumerate(range(23,26)):
        t=(i+1)/3.0; cx=round(shx+off*t)
        rect(g,cx,r,cx+1,r,skin)
        if line: put(g,cx-1,r,'O'); put(g,cx+2,r,'O')
    if line: cx=round(shx+off); put(g,cx,26,'O'); put(g,cx+1,26,'O')
def side_frame(phase):
    g=grid()
    a=math.cos(phase)*3.5                     # leg swing
    liftA=1 if math.sin(phase)>0.55 else 0     # foot lifted while swinging forward
    liftB=1 if math.sin(phase)<-0.55 else 0
    arm(g,9,-a*0.8,'s','w')                    # far arm (behind body)
    leg(g,10,-a,liftB,'p','k')                 # far leg
    rect(g,3,19,7,27,'B'); rect(g,3,25,7,27,'b'); put(g,4,20,'L'); put(g,5,20,'L'); rect(g,3,19,3,27,'b')  # backpack
    rect(g,8,19,13,26,'W'); rect(g,8,19,8,26,'w'); rect(g,8,20,8,23,'b')  # torso + strap
    rect(g,13,20,13,24,'T'); put(g,13,25,'t')                          # tie hanging in front
    rect(g,8,26,13,27,'P')
    leg(g,11,a,liftA,'P','K')                  # near leg
    arm(g,10,a*0.9,'S','W',True)               # near arm
    paste(g,SIDE_HEAD)
    g=outline(g)
    bob=1 if abs(math.cos(phase))<0.45 else 0  # body rises at the passing position
    if bob: g=g[1:]+[['.']*W]
    return g
def front_frame(blink=False):
    g=[list(r) for r in FRONT]
    if blink:
        for y in (13,14):
            for x in (9,15):
                g[y][x]='S'
        g[14][9]='O'; g[14][15]='O'
    return g
def back_frame(step):
    g=grid()
    paste(g,BACK_HEAD); paste(g,BACK_BODY,19)
    legs=["......OPPPPPPPO.....","......OPPPpPPPO.....","......OPPPOPPPO.....","......OPpPOPpPO.....","......OPPPOPPPO.....",".....OKKKKOKKKKO....",".....OOOOOOOOOOO...."]
    for i,r in enumerate(legs): g[27+i]=list(r)
    if step:
        cols=range(5,11) if step<0 else range(10,16)
        for y in (30,31,32,33):
            for x in cols:
                if x==10: continue
                g[y-1][x]=g[y][x] if y<33 or g[y][x]!='O' else g[y-1][x]
        for x in cols:
            if x!=10: g[33][x]='.'
    if False:  # old
        side=1 if step>0 else 0
        x0,x1=(6,10) if side==0 else (10,15)
        for x in range(x0,x1): g[33][x]='.'
        for x in range(x0+ (1 if side==0 else 0), x1-(0 if side==0 else 1)):
            g[32][x]='K' if g[32][x]=='K' else g[32][x]
        # shorten: move shoe up one row
        for x in range(x0,x1):
            g[31][x]=g[32][x] if g[32][x]!='.' else g[31][x]
            g[32][x]='O' if g[32][x] in 'K' else g[32][x]
        g=outline([[c if c!='O' else '.' for c in row] for row in g]) if False else g
    return g
frames={}
frames['front']=front_frame(); frames['blink']=front_frame(True)
for i in range(8): frames[f'walk{i}']=side_frame(i*2*math.pi/8)
frames['side']=side_frame(math.pi/2*0+math.pi/2)  # legs together
frames['back']=back_frame(0); frames['backL']=back_frame(-1); frames['backR']=back_frame(1)
names=list(frames)
sheet=Image.new('RGBA',(W*len(names),H),(0,0,0,0))
for i,n in enumerate(names):
    for y,r in enumerate(frames[n]):
        for x,c in enumerate(r):
            if c!='.': sheet.putpixel((i*W+x,y),tuple(int(PAL[c][k:k+2],16) for k in (1,3,5))+(255,))
sheet.save('sheet.png'); json.dump(names,open('names.json','w'))
prev=Image.new('RGBA',(sheet.width*6+len(names)*12,H*6+20),(196,212,240,255))
for i,n in enumerate(names):
    fr=sheet.crop((i*W,0,(i+1)*W,H)).resize((W*6,H*6),Image.NEAREST); prev.alpha_composite(fr,(i*(W*6+12),10))
prev.save('preview.png'); print(names)
