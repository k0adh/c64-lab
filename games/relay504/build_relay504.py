#!/usr/bin/env python3
"""Deterministic 512 KiB Ocean CRT builder; Python stdlib only.
Optional --assemble rebuilds bank 0 from the ACME source instead of the
embedded preassembled bank. The remaining 63 banks contain 504 full maps.
"""
import argparse
import base64
import hashlib
import itertools
import random
import struct
import subprocess
import zlib
from collections import deque
from pathlib import Path

BOOT_Z = "eNrtk1GIG0UYx3ezO9lssptsdje5TS04raX2UHpbr6dHVVraIrUcRfqinAhrW6ERLPqmUM6rMODL1Lu3IhwesVucQtC++WBoLgnn7akwah6OXk7qg6GCSChYrz4Yv81WW4sP7eFLYX9Jdr7MfPt93/+bGXVanW42vhl3316p9D9kTxGRjRCBvUv1DtXXqnqnqq8xgW7itMBZn5Y4E0iCyOwMkVidoIoxL1xKzMpL/GZX6qJlfn1CqPcfINgoKI4kcZCEQVLqbklhVyojta2tOeGRZeP3amJNlWhirSqEo7DGHOpw9hDNc5aiRWgQxZxu4TTRoVKHym2aaVOzTYrEYTJ12kwk2sQ7dUiqkyIssy9JgrUgt0BkkmIyQWyFqBU5qoJlZ1NL/Lewkq66zH/xnZ5ZEWoXW3NHFKbMHVm9dnUz72FzAZ9s4r1N/EEzkHpWIPZygdwrBIlePkC9rRNf1xc1brK9RONaV/O1YB+Xw0KiF2EZsjuhtX3B1/DW5tkDSXowyUR64Ao9eMUDTXKowCJ22CpfU6ep8IOvp9NOeRpKd6Ft8t1tq9ZH6eYWk4gJmbIkBynSJAkSXZIBmUooE1aH4L00vtxY4uvdTFfpqotD/Ndopl7nNyqP1t5rzdUVlpurry4b1/G5BnsNFvFKY+Lywi3JSS5BSwOFJyMNgTjzU4A++5EU/Cwx/BzJ+4VA5GgxP6E0ggRH3YEhwYwBRtfAHzUupQOv92lwAkK90QiOc8U3+XxoHuMqe3U2vWjit5qQfVCab5Csnye5f6pZaoB7kZ0iaThRmXmBnZhN01MKQ/TUKpSKX26G1S41IEZX9/UgNTMUnoBoL2Yy0CEn3B1QEbpuX7iQO5+d+LhxIX/eqB1thW0j6drrLaI45cdJBiyn3CaqN5u8WPuiOZvy1h3fKovE8u2yQOwVL9rFpkJbiq875V10EfQ4ZZd+pfg23tU8+61Cv1N8KzS/V2hbqTZGQ/uKQleV6sLA7ih0TfEqbpCeSY7/nL7Gb6iud+gwoLoXTw7n4F/V5MEf/OZg6N30iz11scgRM+C4eOHe/P31oo3i6+FREtpsGxXbYKE2e58m2ywf3oMkKYarcG2ETlXoPN8ffpiUhkV+3C8NJ7gHT5m/As8Un4SnwV9kCXCuiuBJQo+nYRbz8YHfGFy122sy3zGI8RibvmPW4AWY3QfXQvCY6LGExySPyR5DHkt6TPG0jJJAYv9MrXam7zgCYIS/8dN/nh43hKn9k5OT+6eEqWNHDz8Ho/PM1Gp/cpsg7Hjh7fmlnrPv5MznV1PuS9Of8HV86M1zcgQakIxQAGsPdt0RF5swYn0Phn+uiw3RjIz8Hh1lCxgQNQ0/OYotJNk508K2KWYtXbVtJG/B98yz9wS+X0yMsIZFXAJ7BD4Yj4Ga3f/hCQ0wsGWIEsImknJFZJbwxrijF2HGMXc3RNTEEi6KBc227ltCVA0ejaJYO3Ehq+WkDLZTCCNHtXdGftB3cLNgTpRSUS6sZgcbpkMA65YbRgNp0XpKtKA5sppMIhNlbayLm9DO+6puSLRknDNxOleybBWqemIgGg6NiSxk38qzAaIW4vDYQUDo6YYRR/5doZ2D4BqEv51jA+UNTgq8nFRNFIaE9iETP0jkwz2yC2YWp2D3w5mcqSpqVoTrPLbL/V9y9GNiYmJiYmJiYmJiYmJiYmJiYmJiYmLu5C+HZ1Nd"
W, H = 40, 24
WALL, FLOOR, RELAY, LOCKED = 0x60, 0x61, 0x62, 0x63
START, EXIT = (1, 1), (38, 21)
PALETTES = (12, 14, 6, 4, 8, 5, 3, 13, 10)

def neighbors(pos):
    x, y = pos
    return ((x+1,y),(x-1,y),(x,y+1),(x,y-1))

def distances(grid, point):
    dist = {point: 0}
    q = deque([point])
    while q:
        p = q.popleft()
        for n in neighbors(p):
            x,y = n
            if 0 <= x < W and 0 <= y < H and grid[y*W+x] != WALL and n not in dist:
                dist[n] = dist[p]+1
                q.append(n)
    return dist

def bcd(n):
    assert 0 <= n <= 9999
    s = f"{n:04d}"
    return bytes((int(s[2:],16),int(s[:2],16)))

def room_data(sector, room):
    """Randomized depth-first maze with extra connections and relay objectives."""
    rng = random.Random(0x504000 + sector*2048 + room)
    grid = bytearray([WALL])*(W*H)
    def carve(pos): grid[pos[1]*W+pos[0]] = FLOOR
    carve(START)
    seen = {START}
    stack = [START]
    while stack:
        x,y = stack[-1]
        cand = [(x+dx,y+dy) for dx,dy in [(2,0),(-2,0),(0,2),(0,-2)]
                if 1 <= x+dx <= 37 and 1 <= y+dy <= 21 and (x+dx,y+dy) not in seen]
        if not cand:
            stack.pop()
            continue
        a,b = rng.choice(cand)
        carve(((a+x)//2,(b+y)//2)); carve((a,b))
        seen.add((a,b)); stack.append((a,b))
    # Add nonuniform loops, making route planning less trivial.
    walls = []
    for y in range(1,22):
        for x in range(1,38):
            if grid[y*W+x] != WALL: continue
            horizontal = grid[y*W+x-1] == FLOOR and grid[y*W+x+1] == FLOOR
            vertical = grid[(y-1)*W+x] == FLOOR and grid[(y+1)*W+x] == FLOOR
            if horizontal or vertical: walls.append((x,y))
    rng.shuffle(walls)
    for p in walls[:(sector+room)%9+2]: carve(p)
    carve(EXIT)  # exit is a single-entry alcove beyond the maze interior
    d = distances(grid, START)
    assert EXIT in d
    # Scatter one relay in each distance band; don't put relays on endpoints.
    cells = sorted((p for p in seen if p not in (START,EXIT)), key=lambda p:(d[p],p))
    relays = [rng.choice(cells[i*len(cells)//3:(i+1)*len(cells)//3]) for i in range(3)]
    for x,y in relays: grid[y*W+x] = RELAY
    grid[EXIT[1]*W+EXIT[0]] = LOCKED
    # Exact ideal step count for all six permutations (path can pick up a
    # relay early, which can only improve the route, never make it worse).
    ds = {p:distances(grid,p) for p in [START,*relays,EXIT]}
    par = min(sum(ds[a][b] for a,b in zip(route,route[1:]))
              for p in itertools.permutations(relays)
              for route in [(START,*p,EXIT)])
    assert len(d) == sum(c != WALL for c in grid)
    title = f"SECTOR {sector:02d} VAULT {room+1} / RELAY RECOVERY".encode("ascii")
    metadata = bytes((PALETTES[(sector-1)%len(PALETTES)],))+bcd(par)+title
    return bytes(grid)+metadata.ljust(64,b'\0')

def build(out, acme=None):
    if acme:
        asm = Path(__file__).with_name("relay504.asm")
        boot = out.with_suffix(".boot.bin")
        subprocess.run([acme,"-f","plain","-o",str(boot),str(asm)],check=True)
        bank0 = boot.read_bytes()
        boot.unlink()
    else:
        bank0 = zlib.decompress(base64.b64decode(BOOT_Z))
    assert len(bank0)==8192 and bank0[4:9]==b"\xc3\xc2\xcd80"
    banks=[bank0]
    rooms = set()
    for sec in range(1,64):
        levels = [room_data(sec,r) for r in range(8)]
        for level in levels:
            assert len(level)==1024 and level[:960].count(RELAY)==3
            assert level[:960] not in rooms
            rooms.add(level[:960])
        banks.append(b''.join(levels))
    assert len(rooms)==504 and all(len(b)==8192 for b in banks)
    # CRT header: Ocean type 1/512 KiB variant, 8 KiB mapping.
    header=struct.pack(">16sIHHBB6x32s",b"C64 CARTRIDGE   ",64,0x0100,5,0,1,b"RELAY 504")
    crt=header+b''.join(struct.pack(">4sIHHHH",b"CHIP",8208,0,i,0x8000,8192)+b
                       for i,b in enumerate(banks))
    assert len(crt)==525376
    out.write_bytes(crt)
    print(f"{out}: {len(crt):,} bytes (524,288 ROM + CRT metadata)")
    print("504 unique vaults; 64 banks; SHA256",hashlib.sha256(crt).hexdigest())
    return crt

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=Path("relay504.crt"))
    p.add_argument("--assemble",metavar="ACME",help="assemble from relay504.asm using this ACME executable")
    a=p.parse_args()
    build(a.output,a.assemble)
