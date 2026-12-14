; Midnight Express | ACME syntax | stock C64 KERNAL IRQ, sprite 0 only
; Assemble: acme -f cbm -o runner.prg runner.asm
; BASIC loader includes these bytes. No separate load required.
* = $c000
install:
    ldx #<tick
    ldy #>tick
vector:
    sei
    stx $0314
    sty $0315
    cli
    rts

; KERNAL entry has already saved A/X/Y. Continue through normal handler.
tick:
    inc $d000
    bne check
    inc $d010
check:
    lda $d010
    beq bob
    lda $d000
    cmp #88             ; 256 + 88 = right edge
    bcc bob
    lda #0
    sta $d010
    sta $d000
bob:
    lda $d000
    and #8
    lsr
    lsr                 ; 0 or 2, carry clear
    adc #158
    sta $d001
    jmp $ea31
stop:
    ldx #$31
    ldy #$ea
    jmp vector
