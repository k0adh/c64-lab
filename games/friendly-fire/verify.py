"""Run after acme -l symbols friendly-fire.asm. Requires py65."""
from pathlib import Path
from py65.devices.mpu6502 import MPU
sym={s.split()[0]:int(s.split()[2][1:],16) for s in Path('symbols').read_text().splitlines() if '= $' in s}
raw=Path('friendly-fire.prg').read_bytes()
def boot(hz):
 global cpu,m
 cpu=MPU(pc=0x80d)
 m=cpu.memory
 m[2049:2049+len(raw)-2]=raw[2:]
 m[0xdc01]=255
 until('frame')
 m[0xd012]=24 if hz==50 else 3
 frame()
 assert val('rate')==hz
def val(name,n=0):return m[sym[name]+n]
def until(where,keys='',pads=(0,0)):
 for _ in range(30000):
  if cpu.pc==sym[where]:return
  if cpu.pc==sym["detect"] and m[0xd012]==3:m[0xd011]=27
  port=m[0xdc00]
  if not m[0xdc02]:m[0xdc00]=255-pads[1]
  p=255-pads[0]
  for k in keys:
   col,row={'a':(1,2),'w':(1,1),'d':(2,2),'j':(4,2),'i':(4,1),'l':(5,2),' ':(7,4),'f':(0,5),'r':(2,1),'q':(7,6)}[k]
   if not (port>>col)&1:p&=~(1<<row)
  m[0xdc01]=p
  cpu.step()
 raise RuntimeError(hex(cpu.pc))
def frame(keys='',pads=(0,0)):
 assert cpu.pc==sym['frame']
 m[0xd011]=27
 cpu.step();cpu.step()
 m[0xd011]=155
 until('frame',keys,pads)
def state():return bytes(m[sym['state']:sym['stateend']])
def run(hz,joystick=False):
 boot(hz);frame('f' if joystick else ' ')
 assert val('joy')==int(joystick)
 seen=[]
 for k in range(2*hz):
  t=len(seen)
  before=val('ticks')
  if t<10:keys,pads='awli',(20,24)
  else:keys,pads='dwji',(24,20)
  if joystick:frame('',pads)
  else:frame(keys)
  if before!=val('ticks'):seen.append(state())
 assert len(seen)==60
 assert seen[0][:2]==bytes([30,118]) and seen[0][10:12]==bytes([195,212])
 return seen
if __name__=='__main__':
 assert run(50)==run(60)==run(60,True)
 boot(60);frame(' ')
 for _ in range(400):frame()
 assert not val('lives')
 frame('r');frame('r')
 assert val('lives')==3 and val('number')==1
 frame('q');frame('q')
 assert not m[0xd015]
 print('Replay, keyboard, joystick, loss, restart and title OK')

def pilots():
 keys=''
 for i in range(2):
  threats=[j for j in range(4,8) if val('ypos',j) and (j>=6)==bool(i)]
  if not threats: continue
  j=max(threats,key=lambda j:val('ypos',j))
  target=val('xpos',j)
  direction=1 if val('drift',j)==1 else -1
  for _ in range(max(0,(val('ypos',i)-val('ypos',j))//16)):
   target+=direction
   if target in (val('low',j-4),val('high',j-4)):direction=-direction
  d=target-val('xpos',i)
  if abs(d)>1:keys+=('jl' if i else 'ad')[d>0]
  if abs(d)<=5:keys+='i' if i else 'w'
 return keys

def match(hz,show=None,record=None,replay=None):
 boot(hz);frame(' ')
 trace=[]
 while val('lives') and val('number')<5 and len(trace)<650:
  old=val('ticks')
  keys=pilots() if replay is None else replay[len(trace)]
  frame(keys)
  if old==val('ticks'):continue
  if record is not None:record.append(keys)
  trace.append(state())
  assert sum(val('points',i) for i in range(2))+3-val('lives')+val('remaining')==4*val('number')
  if show:show(len(trace))
 print(hz,len(trace),val('number'),val('points'),val('points',1),val('lives'))
 assert val('number')==5 and val('points') and val('points',1)
 return trace

if __name__=='__main__':
 keys=[]
 pal=match(50,record=keys)
 assert pal==match(60,replay=keys)
 # Both shots touch one drone on exactly the same tick.
 for parity in (0,1):
  boot(60);frame(' ')
  m[sym['ticks']]=parity
  for i in (2,3):
   m[sym['xpos']+i]=val('xpos',4)
   m[sym['ypos']+i]=val('ypos',4)+8
  frame();frame()
  assert val('points',1-parity)==1 and val('points',parity)==0
  assert val('remaining')==3
 print('Recorded replay and alternating contested hits OK')
