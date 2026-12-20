#!/usr/bin/env python3
"""Build the C64 Tape/64 program from 3 SPY intraday CSVs. Python 3.10+, ACME."""
import csv
from decimal import Decimal as Dec, ROUND_HALF_UP, ROUND_FLOOR, ROUND_CEILING
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
import subprocess
import os
import struct

os.chdir(Path(__file__).resolve().parent)
out = Path('build')
out.mkdir(exist_ok=True)
dates = ['2026-12-08','2026-12-07','2026-07-28']
ny = ZoneInfo('America/New_York')
def cents(v):
    return v.quantize(Dec('.01'),rounding=ROUND_HALF_UP)
def price(v):
    s = f'{cents(v):06.2f}'
    assert len(s)==6 and 0<=v<1000, s
    return s
def load(day):
    data=[]
    with open('bars/spy_'+day+'_5min.csv',encoding='utf-8-sig',newline='') as f:
        for i,b in enumerate(csv.DictReader(f)):
            t=datetime.fromisoformat(b['time'].replace('Z','+00:00'))
            assert t.tzinfo
            t=t.astimezone(ny)
            assert t==datetime.fromisoformat(day+'T09:30').replace(tzinfo=ny)+timedelta(minutes=i*5),t
            op,hi,lo,cl=[Dec(b[k]) for k in ('open','high','low','close')]
            assert 0 < lo <= min(op,cl) <= max(op,cl) <= hi < 1000
            data.append((t,op,hi,lo,cl))
    assert len(data)==78
    return data
days=[load(d) for d in dates]

# 5x7 pixel drawings. Values are the five bits of each row, in hex.
spec = {
'0':'0e11131519110e','1':'040c040404040e','2':'0e11010204081f','3':'1e01010601110e',
'4':'02060a121f0202','5':'1f101e0101110e','6':'0608101e11110e','7':'1f010204080808',
'8':'0e11110e11110e','9':'0e11110f01020c',
'A':'0e11111f111111','B':'1e11111e11111e','C':'0f10101010100f','D':'1e11111111111e',
'E':'1f10101e10101f','F':'1f10101e101010','G':'0f10101311110f','H':'1111111f111111',
'I':'0e04040404040e','J':'0702020202120c','K':'11121418141211','L':'1010101010101f',
'M':'111b1515111111','N':'11191513111111','O':'0e11111111110e','P':'1e11111e101010',
'Q':'0e11111115120d','R':'1e11111e141211','S':'0f10100e01011e','T':'1f040404040404',
'U':'1111111111110e','V':'11111111110a04','W':'11111115151b11','X':'11110a040a1111',
'Y':'11110a04040404','Z':'1f01020408101f','/':'01010204081010','.':'00000000000c0c',
':':'000c0c000c0c00','-':'0000001f000000','+':'0004041f040400','%':'19190204081313',
' ':'00000000000000','!':'04040404040004','=':'00001f001f0000','>':'00080402040800',
'<':'00020408040200','|':'04040404040404','*':'00040e1f0e0400'
}
font={k:bytes.fromhex(v) for k,v in spec.items()}
assert all(len(m)==7 for m in font.values())
class Bank:
    def __init__(self,letters=True):
        self.data=[bytes(8) for _ in range(96 if letters else 1)]
        if letters:
            for c,rows in font.items():
                if ord(c)>95: continue
                self.data[ord(c)]=bytes(((v<<2) | (v<<1)) if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' else (v<<2) for v in rows)+b'\x00'
    def add(self,s):
        s=bytes(s)
        assert len(s)==8
        if s not in self.data: self.data.append(s)
        return self.data.index(s)
    def block(self,rows,w,h):
        assert len(rows)==h*8
        return [self.add([v>>(8*(w-1-x))&255 for v in rows[8*y:8*y+8]]) for y in range(h) for x in range(w)]
    def write(self,name):
        print(name, len(self.data),'tiles')
        assert len(self.data)<=256
        (out/(name+'.bin')).write_bytes(b''.join(self.data).ljust(2048,b'\0'))

hud=Bank()
class ChartBank(Bank):
    # The axis and time line use just a small subset of the alphabet.
    def __init__(self):
        super().__init__()
        self.free=[i for i in range(1,96) if chr(i) not in ' 0123456789.:MINBARSET']
    def add(self,s):
        s=bytes(s)
        if s in self.data and self.data.index(s) not in self.free:
            return self.data.index(s)
        if len(self.data)>=256 and self.free:
            i=self.free.pop()
            self.data[i]=s
            return i
        return super().add(s)
chart=ChartBank()
class TapeBank(Bank):
    def __init__(self):
        super().__init__(False)
        self.bottom=[bytes(8)]
    def block(self,rows,w,h):
        cells=[]
        for x in range(w):
            v=bytes((b>>(8*(w-1-x)))&255 for b in rows)
            self.data.append(v[:8])
            self.bottom.append(v[8:])
            cells.append(len(self.data)-1)
        return cells+[n+128 for n in cells]
tape=TapeBank()
# Large custom display type. Angled corners, tabular figures.
patterns={
'0':['01110','11011','11011','11011','11011','11011','01110'],
'1':['00110','01110','00110','00110','00110','00110','01111'],
'2':['11110','00011','00011','01110','11000','11000','11111'],
'3':['11110','00011','00011','01110','00011','00011','11110'],
'4':['00011','00111','01011','11011','11111','00011','00011'],
'5':['11111','11000','11000','11110','00011','00011','11110'],
'6':['01111','11000','11000','11110','11011','11011','01110'],
'7':['11111','00011','00011','00110','00110','01100','01100'],
'8':['01110','11011','11011','01110','11011','11011','01110'],
'9':['01110','11011','11011','01111','00011','00011','11110'],
'S':['01111','11000','11000','01110','00011','00011','11110'],
'P':['11110','11011','11011','11110','11000','11000','11000'],
'Y':['11011','11011','11011','01110','00100','00100','00100']
}
def display(c):
    # 20 x 28 numeral, six-pixel stems, four-pixel horizontals.
    s=patterns[c]
    rows=[0]*32
    for j in range(7):
        for i in range(5):
            if s[j][i]=='0': continue
            left, right=i*4,i*4+4
            if c in '0235689SP4Y' and i==1 and s[j][0]=='1' and s[j][2]=='0': right-=2
            if c in '023456789SPY' and i==3 and s[j][4]=='1' and s[j][2]=='0': left+=2
            if c=='Y' and j>=4: left-=1;right+=1
            for y in range(4*j+2,4*j+6):
                for x in range(left,right): rows[y]|=1<<(21-x)
    # Smooth single-pixel joins at the outside of terminal strokes.
    r2=rows.copy()
    for y in range(1,31):
        a=rows[y]
        r2[y] |= ((a<<1)|(a>>1)) & (rows[y-1]|rows[y+1])
    return hud.block(r2,3,4)
large={c:display(c) for c in patterns}
period=hud.block([0]*24+[0x7e]*6+[0]*2,1,4)
def tapeletter(c):
    if c=='.':
        return tape.block([0]*11+[0x3c]*4+[0],1,2)
    r=[0]
    for v in font[c]:
        bits=0
        for x in range(5):
            if v & (16>>x):bits|=7<<(12-x*3) if x<4 else 6
        r.extend([bits,bits])
    return tape.block(r+[0],2,2)
tfont={c:tapeletter(c) for c in 'SPY0123456789.'}
tfont[' ']=[0,0]
tfont['^']=tape.block([0,0,0x0180,0x03c0,0x07e0,0x0ff0,0x1ff8,0x3ffc,0x3ffc,0x7ffe,0x7ffe,0,0,0,0,0],2,2)
tfont['v']=tape.block([0,0,0,0,0,0x7ffe,0x7ffe,0x3ffc,0x3ffc,0x1ff8,0x0ff0,0x07e0,0x03c0,0x0180,0,0],2,2)
tfont['=']=tape.block([0]*6+[0x7ffe]*4+[0]*6,2,2)
tfont['*']=tape.block([0]*5+[0x18,0x3c,0x7e,0x7e,0x3c,0x18]+[0]*5,1,2)

# Color numbers on the VIC-II.
K,W,RED,CY,PUR,GR,BL,Y,OR,BR,DN,DARK,GREY,UP,LB,LG=range(16)
screen=[32]*1000
ink=[1]*1000
def insert(x,y,s,col):
    vals=list(s.encode('ascii')) if isinstance(s,str) else list(s)
    cols=[col]*len(vals) if isinstance(col,int) else col
    assert len(vals)==len(cols) and x+len(vals)<=40 and x>=0
    screen[y*40+x:y*40+x+len(vals)]=vals
    ink[y*40+x:y*40+x+len(vals)]=cols
def fill(x,y,w,h,cc):
    for j in range(h):insert(x,y+j,[32]*w,cc)
def logo():
    slash=hud.add([0x0f,0x0f,0x1e,0x1e,0x3c,0x3c,0x78,0x78])
    insert(0,0,[slash]*3,[DN,Y,CY])
    insert(4,0,'TAPE/64',[W]*4+[CY]*3)
logo()
insert(14,0,'08 DEC 2026',LG)
rule=hud.add([0,0,0,255,0,0,0,0])
insert(0,1,[rule]*40,[CY]*11+[DARK]*29)
for x,letter in enumerate('SPY'):
    for i in range(4):insert(x*3,i+2,large[letter][i*3:i*3+3],Y)
fill(10,2,16,4,W)
for i in range(4):insert(19,2+i,[period[i]],W)
insert(32,2,'VS OPEN',LG)
insert(0,6,'OPEN',CY); insert(14,6,'HIGH',CY); insert(28,6,'LOW',CY)
for x in [5,19,33]:fill(x,6,6,1,W)
# Axis labels and dashed session grid. Blank line 7 accommodates charset switch.
for i in range(8):insert(33,i+8,[chart.add([0x08]*8)],DARK)
insert(34,8,'000.00',LG);insert(34,12,'000.00',LG);insert(34,15,'000.00',LG)
insert(0,16,'09:30',LG)
insert(11,16,'5 MIN BARS',CY)
insert(32,16,'12:10 ET',W)
# Two narrow punched strips frame the scrolling band.
holesTop=chart.add([0,0,0,0x3c,0x3c,0,0,0])
# Use a character that also maps to a blank in the scroller font.
holesBottom=200
hud.data.extend([bytes(8)]*(holesBottom+1-len(hud.data)))
hud.data[holesBottom]=bytes([0,0,0,0,0x3c,0x3c,0,0])
insert(0,17,[holesTop]*40,GREY)
insert(0,20,[holesBottom]*40,GREY)
def key(x,y,k,hint):
    vals=[hud.add([v^255 for v in hud.data[ord(c)]]) for c in k]
    insert(x,y,vals,CY)
    insert(x+len(k)+1,y,hint,LG)
key(0,22,'SPACE','PAUSE')
key(14,22,'N','STEP')
key(23,22,'R','REWIND')
key(34,22,'D','DAY')
key(0,24,'S','SPEED')
insert(8,24,'2X',W)
key(14,24,'M','SOUND')
insert(22,24,'OFF',W)
insert(28,24,'BAR',LG)
insert(32,24,'00/78',W)
# Small block decoration, independent of the data.
sl=hud.add([0,0x0e,0x1c,0x38,0x70,0xe0,0,0])
insert(38,24,[sl]*2,[CY,LB])
play=hud.add([0x40,0x60,0x70,0x78,0x70,0x60,0x40,0])
pause=hud.add([0x66]*7+[0])
bigup=hud.block([0,0x180,0x3c0,0x7e0,0xff0,0x1ff8,0x3ffc,0x7ffe,0x7ffe,0x7e0,0x7e0,0x7e0,0x7e0,0x7e0,0,0],2,2)
bigdn=hud.block([0,0,0x7e0,0x7e0,0x7e0,0x7e0,0x7e0,0x7ffe,0x7ffe,0x3ffc,0x1ff8,0xff0,0x7e0,0x3c0,0x180,0],2,2)
flat=hud.block([0]*6+[0x7ffe]*4+[0]*6,2,2)
stripe=chart.add([0x00,0x88,0,0,0,0,0,0])
blankgrid=[stripe,0,0,0,chart.add([0x88,0,0,0,0,0,0,0]),0,0,chart.add([0,0,0,0,0,0,0x88,0])]
for y in range(8):
    insert(0,8+y,[blankgrid[y]]*33,DARK)
# Record tables are transposed into pages for absolute,X addressing.
tables={}
def field(k,s):
    if isinstance(s,str):s=s.encode('ascii')
    for i,b in enumerate(s):
        tables.setdefault(k+str(i),[]).append(b)
def dircode(v):return (UP,'^',bigup) if v>0 else ((DN,'v',bigdn) if v<0 else (Y,'=',flat))
axis=[]
datecode=[]
tapes=[]
candles=[]
for day,session in zip(dates,days):
    h=max(v[2] for v in session)
    l=min(v[3] for v in session)
    axisbottom=int(l.to_integral_value(rounding=ROUND_FLOOR))
    axistop=int(h.to_integral_value(rounding=ROUND_CEILING))
    def pos(v):return 1+round((axistop-v)*61/(axistop-axisbottom))
    axis.append(''.join(price(Dec(v)) for v in (axistop,Dec(axistop+axisbottom)/2,axisbottom)))
    dt=session[0][0]
    month='JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()[dt.month-1]
    datecode.append(f'{dt.day:02} {month} {dt.year:04}')
    low,high=session[0][3],session[0][2]
    opened=session[0][1]
    last=cents(opened)
    for j,(t,op,hi,lo,cl) in enumerate(session):
        low=min(low,lo);high=max(high,hi)
        move=cents(cl)-cents(opened)
        pct=cents(100*move/cents(opened)) or Dec(0)
        sign,_,arrow=dircode(move)
        field('digits',[int(k) for k in price(cl) if k!='.'])
        field('ohl',price(opened)+price(high)+price(low))
        field('chg',f'{move:+.2f}'.rjust(6))
        field('pct',f'{pct:+.2f}%'.rjust(7))
        field('sign',[sign]);field('arrow',arrow)
        field('when', (t+timedelta(minutes=5)).strftime('%H:%M'))
        field('start', session[max(0,j-32)][0].strftime('%H:%M'))
        field('count', f'{j+1:02}')
        start,end=sorted([pos(op),pos(cl)])
        top,bottom=pos(hi),pos(lo)
        rows=[0]*64
        for k in range(top,bottom+1):rows[k]=0x10
        for k in range(start,end+1):rows[k]=0x7c
        shade=dircode(cl-op)[0]
        tiles=[];colors=[]
        for ky in range(8):
            b=rows[ky*8:ky*8+8]
            tiles.append(chart.add(b) if any(b) else blankgrid[ky])
            colors.append(shade if any(b) else DARK)
        candles.append((tiles,colors))
        delta=cents(cl)-last
        last=cents(cl)
        col,mark,_=dircode(delta)
        field('tickcol',[col])
        # Per-print delta refers to the last displayed price, open for the first.
        a=f'{abs(delta):.2f}'
        assert len(a)==4,a
        topchars=[]
        for c in 'SPY '+price(cl)+' '+mark+a+'  * ':
            x=tfont[c];topchars.extend(x[:len(x)//2])
        assert len(topchars)==32,len(topchars)
        tapes.extend(topchars)
for glyphs,inks in candles:field('candle',glyphs+inks)
def asmbytes(s):
    if isinstance(s,str):s=s.encode('ascii')
    return '!byte '+','.join(str(c) for c in s)+'\n'
print('tables',len(tables),'pages')
assert len(tables)<=72
with (out/'tables.inc').open('w') as f:
    for i,(k,arr) in enumerate(tables.items()):
        assert len(arr)==234,(k,len(arr))
        f.write(f'{k} = ${0x3800+i*256:x}\n')
    f.write('print_data = $8000\n')
with (out/'constants.inc').open('w') as f:
    for k in range(12):
        f.write(f'big{k} '+asmbytes([large[str(d)][k] for d in range(10)]))
    for i in range(3):
        f.write(f'date{i} '+asmbytes(datecode[i]))
        f.write(f'axis{i} '+asmbytes(axis[i]))
    f.write('playing '+asmbytes([play]+list(b' REPLAY')))
    f.write('paused '+asmbytes([pause]+list(b' PAUSED')))
    f.write('tape_ink '+asmbytes([Y]*6+[W]*13+[0]*9+[GREY]*4))
    f.write('emptybar '+asmbytes(blankgrid))
(out/'bars.bin').write_bytes(b''.join(bytes(v).ljust(256,b'\0') for v in tables.values()))
(out/'tape.bin').write_bytes(bytes(tapes))
(out/'screen.bin').write_bytes(bytes(screen).ljust(1024,b' ')+bytes(ink).ljust(1024,b'\0'))
hud.write('hud');chart.write('chart');(out/'ticker.bin').write_bytes(b''.join(tape.data).ljust(1024,b'\0')+b''.join(tape.bottom).ljust(1024,b'\0'))
subprocess.run(['acme','-f','cbm','-o','SPY-Tape64.prg','-l','build/labels.txt','ticker.asm'],check=True)
print('SPY-Tape64.prg',Path('SPY-Tape64.prg').stat().st_size,'bytes')

# Build a Magic Desk CRT. A one-byte pad lines the program up with $0801.
subprocess.run(['acme','-f','plain','-o','build/cart.bin','cart.asm'],check=True)
boot=(out/'cart.bin').read_bytes()
prg=Path('SPY-Tape64.prg').read_bytes()
assert prg[:2]==b'\x01\x08' and len(prg)-2<=0x9e00-0x0801 and len(boot)<=8192
rom=(boot.ljust(8192,b'\xff')+b'\0'+prg[2:]).ljust(65536,b'\xff')
image=struct.pack('>16sIHHBB6s32s',b'C64 CARTRIDGE   ',64,0x0100,19,0,1,b'',b'TAPE/64 - SPY')
for bank in range(8):
    image+=struct.pack('>4sIHHHH',b'CHIP',0x2010,0,bank,0x8000,8192)
    image+=rom[bank*8192:(bank+1)*8192]
Path('SPY-Tape64.crt').write_bytes(image)
print('SPY-Tape64.crt',len(image),'bytes')
