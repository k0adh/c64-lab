"""Host simulation of the C64 Lab mailbox proposal.

Run with Python 3.10 or newer. Each direction has a single frame slot.
The demo allows one outstanding request on the link.

Wire header, 8 bytes:
    version, source, destination, operation, request ID (16-bit little-endian),
    status, payload length. The payload follows as up to 32 opaque bytes.
"""

from dataclasses import dataclass
from enum import IntEnum
from queue import Empty, Full, Queue
from struct import Struct

VERSION = 1
MAX_PAYLOAD = 32
HEADER = Struct("<BBBBHBB")
ECHO = 1


class Endpoint(IntEnum):
    APPLE_II = 1
    C64 = 2


class Status(IntEnum):
    REQUEST = 0
    OK = 1
    UNSUPPORTED_OPERATION = 2


@dataclass(frozen=True)
class Frame:
    source: Endpoint
    destination: Endpoint
    operation: int
    request_id: int
    status: Status
    payload: bytes = b""

    def __post_init__(self) -> None:
        if self.source == self.destination:
            raise ValueError("Source and destination must differ")
        if not 0 <= self.operation <= 255 or not 0 <= self.request_id <= 65535:
            raise ValueError("Operation or request ID is outside its wire range")
        if len(self.payload) > MAX_PAYLOAD:
            raise ValueError("Payload exceeds the mailbox limit")

    def encode(self) -> bytes:
        return HEADER.pack(
            VERSION, self.source, self.destination, self.operation,
            self.request_id, self.status, len(self.payload),
        ) + self.payload

    @classmethod
    def decode(cls, wire: bytes) -> "Frame":
        if len(wire) < HEADER.size:
            raise ValueError("Incomplete mailbox header")
        version, source, destination, operation, request_id, status, size = (
            HEADER.unpack_from(wire)
        )
        if version != VERSION:
            raise ValueError(f"Unsupported mailbox version {version}")
        payload = wire[HEADER.size:]
        if size != len(payload):
            raise ValueError("Mailbox payload length does not match the frame")
        return cls(Endpoint(source), Endpoint(destination), operation, request_id,
                   Status(status), payload)


class Mailbox:
    def __init__(self) -> None:
        self.inbox = {endpoint: Queue[bytes](maxsize=1) for endpoint in Endpoint}

    def send(self, frame: Frame) -> None:
        try:
            self.inbox[frame.destination].put_nowait(frame.encode())
        except Full as exc:
            raise BufferError("Receiver has not consumed its current frame") from exc

    def receive(self, endpoint: Endpoint, timeout: float = 0.0) -> Frame:
        try:
            return Frame.decode(self.inbox[endpoint].get(timeout=timeout))
        except Empty as exc:
            raise TimeoutError(f"{endpoint.name} received no frame") from exc


def echo_reply(request: Frame) -> Frame:
    if request.status != Status.REQUEST:
        raise ValueError("Expected a request frame")
    supported = request.operation == ECHO
    return Frame(
        request.destination, request.source, request.operation, request.request_id,
        Status.OK if supported else Status.UNSUPPORTED_OPERATION,
        request.payload if supported else b"",
    )


def receive_reply(mailbox: Mailbox, request: Frame) -> Frame:
    reply = mailbox.receive(request.source)
    if (
        reply.source != request.destination or reply.operation != request.operation
        or reply.request_id != request.request_id or reply.status == Status.REQUEST
    ):
        raise ValueError("Frame does not match the outstanding request")
    return reply


def main() -> None:
    mailbox = Mailbox()
    pairs = ((Endpoint.APPLE_II, Endpoint.C64), (Endpoint.C64, Endpoint.APPLE_II))
    for request_id, (sender, receiver) in enumerate(pairs, start=1):
        request = Frame(sender, receiver, ECHO, request_id, Status.REQUEST, b"PING")
        mailbox.send(request)
        mailbox.send(echo_reply(mailbox.receive(receiver)))
        reply = receive_reply(mailbox, request)
        if reply.status != Status.OK or reply.payload != request.payload:
            raise RuntimeError("Echo round trip did not return the sent bytes")
        print(f"{sender.name} -> {receiver.name} -> {sender.name}: {reply.payload!r}")


if __name__ == "__main__":
    main()
