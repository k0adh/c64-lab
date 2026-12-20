#!/usr/bin/env python3
"""Instruction-level regression with py65, not a full C64 simulator.
Install py65 with pip, run after building relay504.crt.
Model only banked ROM, CPU port, raster polling and CIA joystick inputs.
"""
from pathlib import Path
from collections import deque
from py65.devices.mpu6502 import MPU
import build_relay504 as b

ROOT=Path(__file__).resolve().parent
CRT=(ROOT/'relay504.crt').read_bytes()
BANKS=[CRT[64+i*8208+16:64+(i+1)*8208] for i in range(64)]
class Bus:
    def __init__(self):
        self.ram=bytearray(65536)
        self.bank=0
        self.history=[]
        self.joy=0
        self.raster=249
    def __getitem__(self,a):
        a &= 65535
        port=(self.ram[1]&self.ram[0]) | (0x37&(~self.ram[0]&255))
        if a==1: return port
        if 0x8000<=a<0xa000 and port&3:
            return BANKS[self.bank][a-0x8000]
        if a==0xd012:
            self.raster=250 if self.raster!=250 else 251
            return self.raster
        if a==0xdc00: return 255 ^ self.joy
        if a==0xdc01: return 255
        return self.ram[a]
    def __setitem__(self,a,v):
        a &=65535
        if a==0xde00:
            self.bank=v&63
            self.history.append(self.bank)
        self.ram[a]=v&255

import re
labels={name:int(v,16) for name,v in re.findall(r"\b(\w+)\s*=\s*\$([a-f0-9]+)",(ROOT/"labels.txt").read_text())}
bus=Bus()
cpu=MPU(memory=bus,pc=0x8009)
ram=bus.ram
def rununtil(cond, limit=150000):
    for i in range(limit):
        cpu.step()
        if cond(): return
    raise RuntimeError(f"timeout PC={cpu.pc:04x}, bank={bus.bank}, state={ram[12:25].hex()}")
def roomloaded(sec,room):
    return (ram[12],ram[13],ram[14],ram[15],ram[18])==(sec,room,1,1,3) and ram[0x429]==0x65 and bus.bank==sec and cpu.pc==labels["play"]

# Initial menu: sector 01 and menu text copied.
rununtil(lambda:cpu.pc==labels["input"]) # release on menu entry
rununtil(lambda:cpu.pc==labels["input"]) # menu polling
bus.joy=16
rununtil(lambda:cpu.pc==labels["release"])
bus.joy=0
rununtil(lambda:roomloaded(1,0))
assert ram[0x3000:0x3400]==BANKS[1][:1024]
print("Boot -> first vault, exact bank 1 data, PASS")

def path(start, goal, grid, allow_exit=False):
    prev={start:None};q=deque([start])
    while q:
        p=q.popleft()
        if p==goal:break
        for n in b.neighbors(p):
            x,y=n
            if not (0<=x<b.W and 0<=y<b.H) or n in prev:continue
            tile=grid[y*b.W+x]
            if tile==b.WALL or (tile==b.LOCKED and not allow_exit):continue
            prev[n]=p;q.append(n)
    if goal not in prev:raise AssertionError("unreachable")
    route=[];p=goal
    while p!=start:
        route.append(p);p=prev[p]
    return route[::-1]

def solve_vault(sec,room):
    assert bus.bank==sec
    grid=bytes(ram[0x3000:0x33c0])
    relays=[(i%40,i//40) for i,v in enumerate(grid) if v==b.RELAY]
    route=[];pos=(ram[14],ram[15])
    for target in relays+[b.EXIT]:
        p=path(pos,target,grid,allow_exit=target==b.EXIT)
        route.extend(p);pos=target
    for x,y in route:
        delta=(x-ram[14],y-ram[15])
        bus.joy={(0,-1):1,(0,1):2,(-1,0):4,(1,0):8}[delta]
        if (x,y)==b.EXIT:
            # finish_room loads a different vault, so wait for state change.
            if sec==63 and room==7:
                rununtil(lambda:ram[24]==1)
            else:
                ns,nr=(sec+1,0) if room==7 else (sec,room+1)
                rununtil(lambda:roomloaded(ns,nr))
            bus.joy=0
            return len(route)
        rununtil(lambda:(ram[14],ram[15])==(x,y))
        bus.joy=0
    raise AssertionError("route missing exit")

# Complete 8 real vaults and cross the bank boundary without modifying CPU state.
moves=0
for r in range(8):
    moves+=solve_vault(1,r)
    print(f"Vault 1/{r+1} solved; now bank {bus.bank}, room {ram[13]+1}")
assert bus.history[:9]==[1]*8+[2]
print(f"Bank transition 1 -> 2: PASS ({moves} legal moves)")
# Jump to final vault as test fixture, NOT a claimed whole-game playthrough.
# CPU runs the regular room loader, bank selection and victory code.
load_addr=labels["load_room"]
ram[12]=63;ram[13]=7;cpu.pc=load_addr;cpu.sp=255
rununtil(lambda:roomloaded(63,7))
assert ram[0x3000:0x3400]==BANKS[63][7*1024:8*1024]
moves=solve_vault(63,7)
print(f"Final bank/vault 63/8 solved, victory flag set: PASS ({moves} legal moves)")

# Exercise the ROM copier and renderer for every sector/vault combination
# by entering the real loader at each fixture. No full campaign claim.
for sec in range(1,64):
    for r in range(8):
        ram[12]=sec;ram[13]=r;cpu.pc=load_addr;cpu.sp=255
        # Force fixture screen state so load completion cannot be mistaken.
        ram[0x429]=0
        rununtil(lambda:roomloaded(sec,r))
        expected=BANKS[sec][r*1024:(r+1)*1024]
        assert ram[0x3000:0x3400]==expected,(sec,r,"ROM copy")
        assert ram[0x0400:0x07c0]==expected[:41]+b"\x65"+expected[42:960],(sec,r,"render")
print("All 504 cartridge rooms copied and rendered via native 6502 loader: PASS")
