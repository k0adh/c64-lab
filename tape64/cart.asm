; TAPE/64 - Magic Desk 64K bank 0.
; The same image as the PRG is copied to RAM before the cartridge switches off.
!cpu 6510
* = $8000
!word boot, boot
!byte $c3,$c2,$cd,$38,$30
boot
    sei
    cld
    ldx #$ff
    txs
    ; Set the port latch before enabling outputs to keep ROM visible.
    lda #$37
    sta $01
    lda #$2f
    sta $00
    jsr $fda3       ; set up the CIAs
    jsr $fd50       ; initialise RAM
    jsr $fd15       ; KERNAL vectors
    jsr $ff5b       ; screen, video standard
    sei
    lda #$0b
    sta $d011
    lda #0
    sta $d020
    sta $d021
    ldx #0
.install
    lda loader,x
    sta $c000,x
    inx
    bne .install
    jmp $c000
loader
!pseudopc $c000 {
    lda #0
    sta $fb
    sta $fd
    lda #8
    sta $fe
    ldx #1
.bank
    stx $de00
    lda #$80
    sta $fc
    ldy #0
.copy
    lda ($fb),y
    sta ($fd),y
    iny
    bne .copy
    inc $fe
    lda $fe
    cmp #$9e
    beq .done
    inc $fc
    lda $fc
    cmp #$a0
    bne .copy
    inx
    bne .bank
.done
    lda #$80
    sta $de00
    jmp $080d
}
!if *-loader > 256 { !error "Loader exceeds one page" }
