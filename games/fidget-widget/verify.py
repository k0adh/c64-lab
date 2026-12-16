"""After acme -l symbols fidget-widget.asm, run with Python and py65."""
from pathlib import Path
from itertools import product
from py65.devices.mpu6502 import MPU
sym={s.split()[0]:int(s.split()[2][1:],16) for s in Path('symbols').read_text().splitlines() if '= $' in s}
cpu=MPU(pc=0x80d)
m=cpu.memory
raw=Path('fidget-widget.prg').read_bytes()
m[2049:2049+len(raw)-2]=raw[2:]
def key(k=None):
    if k:
        cpu.a=ord(k)
        cpu.p &= ~2
        cpu.pc=sym['wait']+3
    for _ in range(20000):
        if cpu.pc==sym['wait']:return
        cpu.step()
    raise RuntimeError(hex(cpu.pc))
def board():
    return tuple(m[sym['dials']:sym['dials']+5])
def row(i):
    return ''.join(chr(a+64 if a<32 else a) for a in m[1024+i*40:1064+i*40])
key()
solutions={}
for moves in product(range(4),repeat=5):
    state=tuple(-(moves[i-1]+moves[i]+moves[(i+1)%5])%4 for i in range(5))
    assert state not in solutions
    solutions[state]=moves
for par in range(1,16):
    state=board()
    moves=solutions[state]
    assert sum(moves)==par
    key('1')
    if not m[sym['won']]:
        key('R')
        assert board()==state
    if not m[sym['won']]:
        for i,n in enumerate(moves):
            for _ in range(n):key(str(i+1))
    assert board()==(0,)*5 and m[sym['stars']]==par
    print(row(5))
    assert 'ACE!' in row(22)
    key(' ')
assert m[sym['level']]==m[sym['stars']]==0
key('4')
key('4')
key('4')
key('4')
for i,n in enumerate(solutions[board()]):
    for _ in range(n):key(str(i+1))
assert 'LOCKED' in row(22) and not m[sym['stars']]
