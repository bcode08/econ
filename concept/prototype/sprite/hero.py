from PIL import Image
PAL = {
 'O':'#1d1626','H':'#7b4a33','h':'#5b3424','L':'#9c6646','S':'#f4cdb3','s':'#dba88f','E':'#1d1626','M':'#b9776a',
 'W':'#f7f5f1','w':'#cdd1dc','T':'#e0393f','t':'#ae2830','B':'#8a5a3e','b':'#5f3b2a','P':'#2f4170','p':'#223058',
 'K':'#5b3a2d','k':'#3b251c',
}
FRONT = [
"............OO......",
".......OOO.OHHO.OO..",
".....OOHHHOHHHHOHHO.",
"...OOHHHHHHHHHHHHHHO",
"..OHHHLLHHHHHHLLHHHO",
".OHHHHHHHHHhHHHHHHHO",
"OHHhHHHHHHhHHHHHHHHO",
"OHhHHHHHHhHHHHHhHHHO",
"OHHHHHHHHHHHhhHHHHHO",
"OHHHHHHhSSSSSSSSHHHO",
".OHHHHhSSSSSSSSSShHO",
"..OHHOSSOOSSSSOOSSO.",
"..OSSOSSSSSSSSSSSSO.",
"..OSsOSSSESSSSSESSO.",
"...OOSSSSESSSSSESSO.",
"....OSSSSSSSSSSSSSO.",
"....OsSSSSSSMMSSSsO.",
".....OOSSSSSSSSSOO..",
".......OOOSSSOOO....",
".....OOWWWTTWWWOO...",
"...OOBBWWWTTWWWBOO..",
"..OBBBWWWWTTWWWWBBO.",
"..OBBwWWWWTTWWWWwOO.",
"..OBOSSOWWTTWWOSSO..",
"..ObOSSOWWWtWWOSSO..",
"...OOSSOWWWWWWOSSO..",
".....OOOPPPPPOOO....",
"......OPPPPPPPO.....",
"......OPPPpPPPO.....",
"......OPPPOPPPO.....",
"......OPpPOPpPO.....",
"......OPPPOPPPO.....",
".....OKKKKOKKKKO....",
".....OOOOOOOOOOO....",
]
def render(rows, scale):
    w=max(len(r) for r in rows); h=len(rows)
    im=Image.new('RGBA',(w,h),(0,0,0,0))
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if c!='.': im.putpixel((x,y),tuple(int(PAL[c][i:i+2],16) for i in (1,3,5))+(255,))
    return im.resize((w*scale,h*scale),Image.NEAREST)
if __name__=='__main__':
    for i,r in enumerate(FRONT): assert len(r)==20,(i,len(r),r)
    me=render(FRONT,12)
    ref=Image.open('../sprite.png').convert('RGBA'); ref=ref.resize((int(ref.width*me.height/ref.height),me.height),Image.NEAREST)
    m=Image.new('RGBA',(ref.width+me.width+20,me.height),(255,0,255,255)); m.alpha_composite(ref,(0,0)); m.alpha_composite(me,(ref.width+20,0)); m.save('cmp.png')
