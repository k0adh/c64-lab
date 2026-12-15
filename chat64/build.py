"""Tokenize the specific BASIC V2 subset used by chat64.bas."""
import re
import struct
from pathlib import Path

tokens = dict(END=128, GOTO=137, IF=139, GOSUB=141, RETURN=142,
              POKE=151, PRINT=153, OPEN=159, CLOSE=160, GET=161,
              THEN=167, AND=175, OR=176, ABS=182, LEN=195, ASC=198)
tokens.update({'PRINT#':152, '+':170, '-':171, '>':177, '=':178,
               '<':179, 'CHR$':199, 'LEFT$':200})
pattern = re.compile('|'.join(map(re.escape, sorted(tokens, key=len, reverse=True))))


def build(source):
    data = bytearray(b'\x01\x08')
    last = 0
    for line in source.splitlines():
        number, code = line.split(' ', 1)
        assert last < int(number) and len(line) < 80
        last = int(number)
        parts = code.split('"')
        assert len(parts) % 2
        for i in range(0, len(parts), 2):
            parts[i] = pattern.sub(lambda m: chr(tokens[m[0]]), parts[i])
        body = '"'.join(parts).encode('latin1') + b'\0'
        data += struct.pack('<HH', 2049 + len(data) - 2 + 4 + len(body), last)
        data += body
    return data + b'\0\0'


if __name__ == '__main__':
    Path('chat64.prg').write_bytes(build(Path('chat64.bas').read_text()))
