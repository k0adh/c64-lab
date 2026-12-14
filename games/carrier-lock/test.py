from pathlib import Path
from py65.devices.mpu6502 import MPU
sym={s.split()[0]:int(s.split()[2][1:],16) for s in Path('symbols').read_text().splitlines() if '= $' in s}
cpu=MPU(pc=0x80d)
m=cpu.memory
m[0xdc04]=89
raw=Path('carrier-lock.prg').read_bytes()
m[2049:2049+len(raw)-2]=raw[2:]
def val(k):return m[sym[k]]
def run():
 for _ in range(40000):
  if cpu.pc==sym['frame']:return
  cpu.step()
 raise RuntimeError(hex(cpu.pc))
def tick(press=False):
 m[0xdc01]=239 if press else 255
 m[0xd011]=27
 cpu.step();cpu.step()
 m[0xd011]=155
 run()
def codes(s):return bytes(ord(c.upper())%64 for c in s)
def verify(capture=lambda:None):
 run()
 tick(True)
 for i in range(15):
  assert val('count')==i and val('band')==i//5
  assert bytes(m[1024+283:1024+291]) == bytes([2,1,14,4,32,49+i//5,47,51])
  for _ in range(150):
   if i in (0,1) and val('delay')==4:capture()
   if val('pos')==val('target')+val('width')//2:break
   tick()
  speed=[4,3,3][i//5]
  cell=val('pos')-val('target')
  if val('direction')==255:cell=val('width')-1-cell
  error=cell*speed+speed-val('delay')-val('width')*speed//2
  tick(True)
  assert val('offset')==abs(error)
  assert val('best')==val('attempts')==i+1
  assert val('count')==i+1
 assert val('mode')==0 and val('lives')==3
 assert bytes(m[1750:1777])==codes('hits 15/15  best 15  near 0')
 assert ''.join(chr(64+m[1624+valx]) for valx in m[sym['cells']:sym['cells']+15])=='RADIOCHECKHELLO'
 tick();tick(True)
 for _ in range(20):tick(True)
 assert val('count')==0 and val('lives')==3
 for _ in range(420):tick()
 assert val('mode')==0 and val('lives')==0
 tick(True)
 for _ in range(3):tick();tick(True)
 assert val('mode')==0 and val('lives')==0
 tick();tick(True)
 assert val('lives')==3 and val('mode')==1
 assert val('best')==val('near')==val('attempts')==0
 for diff in (-1,10,20):
  tick()
  while True:
   cell=val('pos')-val('target')
   if val('direction')==255:cell=4-cell
   if cell*4+4-val('delay')==diff:break
   tick()
  tick(True)
  assert val('offset')==abs(diff-10)
  label={-1:'early 11 frames ',10:'   dead centre  ',20:'late  10 frames '}[diff]
  assert bytes(m[1556:1572])==codes(label)
 assert bytes(m[1750:1777])==codes('hits 01/03  best 01  near 2')
 print('PASS timing, streaks and near misses')
 print('PASS 15 letters, key hold, timeouts, early taps, replay')
if __name__=='__main__':verify()
