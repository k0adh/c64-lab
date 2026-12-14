"""LINK64 transport prototype: two peers, three bytes per input tick.
Run python3 link64.py --self-test or python3 link64.py --host 127.0.0.1 --port 6464.
This is a host-side TCP prototype, not yet a C64 ACIA driver.
"""
import argparse
import socket
import threading

def packet(tick, bits):
    return bytes((tick & 255, bits & 7, (tick & 255) ^ (bits & 7) ^ 0xA5))

def receive(sock, size):
    data = bytearray()
    while len(data) < size:
        part = sock.recv(size - len(data))
        if not part:
            raise EOFError("peer disconnected")
        data.extend(part)
    return bytes(data)

def validate(data, tick):
    if data[0] != tick or data[1] > 7 or data != packet(tick, data[1]):
        raise ValueError("invalid input packet")
    return data

def match(a, b):
    with a, b:
        try:
            for index, peer in enumerate((a, b)):
                peer.settimeout(10)
                peer.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                peer.sendall(bytes((0x64, 1, index, 0xB7)))
            tick = 0
            while True:
                inputs = [validate(receive(peer, 3), tick) for peer in (a, b)]
                frame = bytes((tick, inputs[0][1], inputs[1][1]))
                frame += bytes((frame[0] ^ frame[1] ^ frame[2] ^ 0xA5,))
                for peer in (a, b):
                    peer.sendall(frame)
                tick = (tick + 1) & 255
        except (OSError, EOFError, ValueError):
            return

def serve(listener):
    while True:
        a, _ = listener.accept()
        try:
            b, _ = listener.accept()
        except BaseException:
            a.close()
            raise
        threading.Thread(target=match, args=(a,b), daemon=True).start()

def self_test():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1",0))
        listener.listen(2)
        address = listener.getsockname()
        def once():
            a,_ = listener.accept()
            b,_ = listener.accept()
            match(a,b)
        worker = threading.Thread(target=once)
        worker.start()
        with socket.create_connection(address, timeout=5) as a, socket.create_connection(address, timeout=5) as b:
            assert receive(a,4) == bytes((0x64,1,0,0xB7))
            assert receive(b,4) == bytes((0x64,1,1,0xB7))
            for n in range(300):
                tick=n&255
                x,y=n%8,(n+3)%8
                p=packet(tick,x)
                a.sendall(p[:1])
                a.sendall(p[1:])
                b.sendall(packet(tick,y))
                expected=bytes((tick,x,y,tick^x^y^0xA5))
                assert receive(a,4)==receive(b,4)==expected
            a.sendall(b"\x00\x00\x00")
            assert b.recv(1)==b""
        worker.join(5)
        assert not worker.is_alive()
    print("PASS: 300 synchronized ticks, wraparound, fragmented writes, invalid packet disconnect")

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--self-test",action="store_true")
    parser.add_argument("--host",default="127.0.0.1")
    parser.add_argument("--port",type=int,default=6464)
    args=parser.parse_args()
    if args.self_test:
        self_test()
    else:
        with socket.socket() as listener:
            listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
            listener.bind((args.host,args.port))
            listener.listen()
            print("LINK64 listening",listener.getsockname(),flush=True)
            serve(listener)
