# SILICA-64

**Carbon & Silicon Software · Design stage**

Can a stock Commodore 64 recognize a digit you draw, learn how you play, or generate a short line of text? This project will measure what the original machine can do with a trained model and a bank-switched cartridge. No model, executable or benchmark results are included yet.

## Hardware constraints

| Resource | Design rule |
| --- | --- |
| CPU | Run all inference on the original, unaccelerated 6510 at roughly 1 MHz. |
| RAM | Stay within the stock 64 KiB. Account for the stack, zero page, display, I/O and ROM mappings. No RAM expansion. |
| Cartridge | Use at most 1 MiB of bank-switched ROM. Target a Magic Desk-compatible board with up to 128 banks of 8 KiB each. |
| Connectivity | Operate offline after power-on. No network, host inference, coprocessor or accelerator. |
| Compatibility | Develop in VICE at normal speed. Validate on an original C64 and a C64 Ultimate at stock speed. Record PAL and NTSC results separately. |

Modern machines may train models, quantize weights, assemble code, build images and generate reference outputs. The C64 must process the user's input, execute the model and select the result locally. Any advertised live learning must also run on the C64.

## First experiment — draw a digit

Use a joystick to move a cursor over an 8 × 8 grid. Fire paints a cell, DEL clears the grid and RETURN asks the model to classify the drawing. Display the predicted digit, runner-up and elapsed frames. A blank grid should prompt the user to draw.

Start with a small feed-forward classifier trained on binary images. The following is a proposed baseline, subject to measurement.

| Layer | Weights | Storage at one byte per weight |
| --- | ---: | ---: |
| 64 binary inputs → 32 hidden units | 2,048 | 2,048 bytes |
| 32 hidden units → 10 digit scores | 320 | 320 bytes |
| **Total** | **2,368** | **2,368 bytes** |

Use signed 8-bit weights. For the first layer, add the weight row for each painted cell. This avoids multiplication and skips empty cells. Start with clipped integer hidden activations, explicit scaling and a wide accumulator for the output layer. Bound each sum including its bias before narrowing it. Rank the raw scores directly.

The weights fit in one bank. Budget biases, scale factors, lookup tables, code and working memory separately. Build a standalone PRG first so the classifier can be tested before the cartridge loader exists.

## Cartridge and memory plan

- Keep the bank-switch routine, active inference loop, input buffer, accumulators and intermediate activations in RAM. Reserve space for the display and interrupt handlers.
- Map one 8 KiB ROM bank at a time. Lay out weight rows contiguously and avoid switching banks inside a dot product. Keep a manifest of bank numbers, offsets, sizes and checksums.
- Reserve space for startup code, model metadata and any tables within the 1 MiB ceiling. Publish a memory map and measured high-water marks with each build.
- Treat cartridge ROM as read-only. Learned state lives in RAM for the session. Cross-session persistence requires a separate, explicit save mechanism.
- Build a CRT for emulator testing and a raw ROM image for the selected board. Verify bank selection and startup on that board before manufacturing.

## Milestones

1. [ ] **Digit recognition.** Export reproducible weights and test vectors. Compare all ten C64 scores against an integer reference for each vector. Report held-out accuracy, memory use and response time.
2. [ ] **Adaptive play.** Predict a player's next move, reveal the prediction and then update the model locally. Compare against a simple frequency baseline using the same recorded moves.
3. [ ] **Language processing.** Build a small vocabulary and context-sensitive response selector. Document which responses are authored and how the system handles unfamiliar input.
4. [ ] **Generative experiment.** Try a tiny quantized next-character model. Publish unedited samples, context length, time to first character and sustained characters per second. Coherent conversation remains an open question.

## Verification

For each model, record its version, training data source and licence, quantization rules, seed, build commands and reference vectors. Include blank, dense and boundary inputs. Test arithmetic agreement separately from prediction quality.

Measure cycles, elapsed frames, peak RAM, ROM bytes and bank switches per inference. Label host simulations, VICE runs and physical hardware results separately. For the final offline demonstration, cold-boot the cartridge with networking disabled and classify a new drawing supplied by the person at the keyboard.

[Back to C64 Lab](../README.md)
