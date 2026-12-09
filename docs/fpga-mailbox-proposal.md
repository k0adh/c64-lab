# Heterogeneous FPGA architecture — Mailbox Protocol

**Date:** 2026-12-08

**Status:** Exploratory proposal; hardware feasibility not yet established.

## Vision

Bring together an Apple II-compatible hardware core, a Commodore 64-compatible hardware core, and potentially a Linux-capable RISC-V soft processor on programmable logic. Each retro machine retains its native programming model. Rather than requiring either retro machine to emulate the other, provide a common interface for invoking services and exchanging results across cores.

An example user experience: an unobtrusive Apple II desktop icon in a Commodore environment launches the Apple II interface. From AppleSoft BASIC, a user could request a Commodore program or service, and vice versa. The discovery is part of the humor; the interoperability is the serious experiment.

## Proposed architecture

- Apple II core: native-compatible 6502 execution, memory and I/O.
- C64 core: native-compatible 6510 execution, VIC-II, SID and I/O.
- RISC-V service processor: optional Linux-capable soft core with suitable memory, interrupt controller and MMU (or investigate a no-MMU Linux configuration). Preserve the existing board management firmware and functionality where possible.
- Shared mailbox or bus bridge: controlled cross-core command and data exchange, with memory isolation and arbitration.
- Display/input routing: allow switching between native environments without assuming both can share physical peripherals simultaneously.

## First architectural milestone: Mailbox Protocol

Prototype the interface in software before modifying FPGA hardware. Define a versioned request/response envelope with source, destination, operation, request ID, payload length, status and bounded payload. Use explicit ownership/handshake, timeouts and error handling; determine clock-domain crossing and interrupt requirements for the hardware implementation.

Demonstrate a round trip: Apple II sends a test request, C64 returns a response, and Apple II displays the result. Repeat in the opposite direction. Then explore program launch and result retrieval. A Linux service processor is an extension, not a prerequisite for the initial experiment.

## Feasibility gates

1. Confirm the exact Commodore 64 Ultimate board revision, FPGA device, available HDL and build/flash access, licensing and recovery procedure.
2. Measure logic, block RAM, timing and external memory utilization of the existing design. Do not assume room for a second retro core or Linux-capable RISC-V processor.
3. Investigate existing Apple II cores and RISC-V/LiteX Linux implementations, including dependencies, resource costs and legal ROM sourcing.
4. Prototype on host emulators or a suitable development FPGA; verify mailbox behavior before attempting integration into the Ultimate.
5. Preserve the working C64 design and provide a verified rollback path before hardware experimentation.

## Success criterion

Two independently executing retro environments exchange a verified command and response using a documented common protocol. Subsequent milestones can add native program invocation, a desktop launcher and Linux-backed services. If the Ultimate cannot accommodate all cores, evaluate alternate FPGA hardware or a software-backed bridge rather than assuming the concept has failed.

This is a research direction, not a claim that the proposed configuration already fits or boots on the target hardware.
