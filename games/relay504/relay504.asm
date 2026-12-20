; RELAY 504 -- Ocean 512 KiB cartridge, stock 6510/VIC-II/CIA.
; ACME: acme -f plain -o boot.bin relay504.asm
; First 8 KiB bank carries this boot/engine; remaining banks contain levels.
!cpu 6510
src = $02
dst = $04
scr = $06
col = $08
map = $0a
sector = $0c
room = $0d
px = $0e
py = $0f
nx = $10
ny = $11
remaining = $12
stepslo = $13
stepshi = $14
key = $15
tone = $16
tmp = $17
winflag = $18
joy = $19
colorwall = $33c0
parlo = $33c1
parhi = $33c2
wall = $60
floor = $61
relay = $62
locked = $63
opened = $64
player = $65

* = $8000
!word cold, cold
!byte $c3,$c2,$cd,$38,$30 ; CBM80 autostart

cold:
    sei
    cld
    ldx #$ff
    txs
    ; Latch first: setting DDR first can bank out the executing ROM.
    lda #$37
    sta $01
    lda #$2f
    sta $00
    ; Disable CIA/VIC interrupts; no BASIC or KERNAL call required.
    lda #$7f
    sta $dc0d
    sta $dd0d
    lda $dc0d
    lda $dd0d
    lda #0
    sta $d01a
    sta $d015
    lda #$ff
    sta $d019
    ; Copy 4096 bytes of game engine to $C000, outside bank window.
    lda #$00
    sta src
    sta dst
    lda #$81
    sta src+1
    lda #$c0
    sta dst+1
    ldx #16
    ldy #0
.copy:
    lda (src),y
    sta (dst),y
    iny
    bne .copy
    inc src+1
    inc dst+1
    dex
    bne .copy
    jmp $c000
!fill $8100-*, $ff

!pseudopc $c000 {
engine:
    ; Copy original uppercase character set from character ROM.
    lda #$33
    sta $01
    lda #0
    sta src
    sta dst
    lda #$d0
    sta src+1
    lda #$20
    sta dst+1
    ldx #8
    ldy #0
.font:
    lda (src),y
    sta (dst),y
    iny
    bne .font
    inc src+1
    inc dst+1
    dex
    bne .font
    lda #$37
    sta $01
    ldx #47
.glyphs:
    lda glyphs,x
    sta $2300,x
    dex
    bpl .glyphs
    ; VIC bank 0, screen $0400, charset $2000, all stock hardware.
    lda $dd02
    ora #3
    sta $dd02
    lda $dd00
    ora #3
    sta $dd00
    lda #$18
    sta $d018
    lda #$1b
    sta $d011
    lda #$08
    sta $d016
    lda #0
    sta $d020
    sta $d021
    sta $dc02
    sta $dc03
    sta $d404
    sta $d40b
    sta $d412
    sta tone
    sta winflag
    lda #4
    sta $d418
    lda #1
    sta sector
    jmp menu

; Full-screen title/sector picker. Bank selection stays at 1..63.
menu:
    lda #0
    sta room
    sta tone
    sta $d404
    lda #<menu_screen
    sta src
    lda #>menu_screen
    sta src+1
    lda #0
    sta dst
    sta col
    lda #4
    sta dst+1
    lda #$d8
    sta col+1
    ldx #4
    ldy #0
.mcopy:
    lda (src),y
    sta (dst),y
    lda #14
    sta (col),y
    iny
    bne .mcopy
    inc src+1
    inc dst+1
    inc col+1
    dex
    bne .mcopy
    lda winflag
    beq .show
    ldx #0
.wtext:
    lda victory,x
    sta $0400+40*21+6,x
    lda #7
    sta $d800+40*21+6,x
    inx
    cpx #28
    bne .wtext
.show:
    jsr show_sector
    jsr release
.mloop:
    jsr frame
    jsr input
    cmp #3
    beq .prev
    cmp #1
    beq .prev
    cmp #4
    beq .next
    cmp #2
    beq .next
    cmp #5
    beq .begin
    jmp .mloop
.prev:
    dec sector
    bne .changed
    lda #63
    sta sector
    bne .changed
.next:
    inc sector
    lda sector
    cmp #64
    bne .changed
    lda #1
    sta sector
.changed:
    jsr show_sector
    jsr release
    jmp .mloop
.begin:
    lda #0
    sta winflag
    jsr release
    jmp load_room
show_sector:
    lda sector
    jsr decimal2
    stx $0400+14*40+19
    sta $0400+14*40+20
    lda #1
    sta $d800+14*40+19
    sta $d800+14*40+20
    rts

; Copy one 1 KiB room from the selected Ocean bank to RAM.
load_room:
    lda #0
    sta $d404
    sta tone
    sta stepslo
    sta stepshi
    sta src
    sta dst
    lda sector
    ora #$80
    sta $de00
    lda room
    asl
    asl
    clc
    adc #$80
    sta src+1
    lda #$30
    sta dst+1
    ldx #4
    ldy #0
.rcopy:
    lda (src),y
    sta (dst),y
    iny
    bne .rcopy
    inc src+1
    inc dst+1
    dex
    bne .rcopy
    lda colorwall
    sta colors
    lda #3
    sta remaining
    lda #1
    sta px
    sta py
    ; Render 24 rows of map from RAM. Row 24 is separately drawn HUD.
    lda #0
    sta map
    sta scr
    sta col
    lda #$30
    sta map+1
    lda #$04
    sta scr+1
    lda #$d8
    sta col+1
    lda #3
    sta tmp
    ldy #0
.rpage:
    lda (map),y
    jsr paint
    iny
    bne .rpage
    inc map+1
    inc scr+1
    inc col+1
    dec tmp
    bne .rpage
.rlast:
    lda (map),y
    jsr paint
    iny
    cpy #192
    bne .rlast
    ldx #39
.hcopy:
    lda hud,x
    sta $07c0,x
    lda #15
    sta $dbc0,x
    dex
    bpl .hcopy
    jsr position_old
    lda #player
    jsr paint
    jsr update_hud
    jmp play

play:
    jsr frame
    jsr input
    cmp #6
    bne .nmenu
    jmp menu
.nmenu:
    cmp #7
    bne .nreset
    jsr release
    jmp load_room
.nreset:
    cmp #1
    bcc play
    cmp #5
    bcs play
    sta key
    lda px
    sta nx
    lda py
    sta ny
    lda key
    cmp #1
    bne .dn
    dec ny
    jmp .check
.dn:
    cmp #2
    bne .lt
    inc ny
    jmp .check
.lt:
    cmp #3
    bne .rt
    dec nx
    jmp .check
.rt:
    inc nx
.check:
    jsr position_new
    lda (map),y
    cmp #wall
    beq play
    cmp #opened
    bne .try_locked
    jmp finish_room
.try_locked:
    cmp #locked
    bne .notlocked
    lda remaining
    bne play
    jmp finish_room
.notlocked:
    cmp #relay
    bne .move
    lda #floor
    sta (map),y
    dec remaining
    jsr beep
.move:
    ; Restore previous map tile then draw player at destination.
    jsr position_old
    lda (map),y
    jsr paint
    lda nx
    sta px
    lda ny
    sta py
    jsr position_old
    lda #player
    jsr paint
    jsr inc_steps
    lda remaining
    bne .hud
    ; Door is at fixed coordinates (38,21) in all rooms.
    ; Change map and redraw green exit. Player never occupies it.
    lda #<($3000+21*40+38)
    sta map
    lda #>($3000+21*40+38)
    sta map+1
    ldy #0
    lda #opened
    sta (map),y
    sta $0400+21*40+38
    lda #5
    sta $d800+21*40+38
.hud:
    jsr update_hud
    jsr delay
    jmp play

finish_room:
    jsr inc_steps
    jsr beep
    inc room
    lda room
    cmp #8
    bcc .advance
    lda #0
    sta room
    inc sector
    lda sector
    cmp #64
    bcc .advance
    lda #1
    sta winflag
    lda #63
    sta sector
    jmp menu
.advance:
    jsr delay
    jmp load_room

; position_* return row pointers and Y=column
position_old:
    ldx py
    ldy px
    jmp rowptr
position_new:
    ldx ny
    ldy nx
rowptr:
    lda rowlow,x
    sta scr
    sta col
    sta map
    lda rowhigh,x
    sta scr+1
    clc
    adc #$2c
    sta map+1
    lda rowhigh,x
    clc
    adc #$d4
    sta col+1
    rts

paint:
    sta (scr),y
    tax
    lda colors-$60,x
    sta (col),y
    rts

inc_steps:
    sed
    clc
    lda stepslo
    adc #1
    sta stepslo
    lda stepshi
    adc #0
    sta stepshi
    cld
    rts

update_hud:
    lda sector
    jsr decimal2
    stx $07c3
    sta $07c4
    lda room
    clc
    adc #$31
    sta $07c6
    lda remaining
    clc
    adc #$30
    sta $07cb
    lda stepshi
    jsr bcd2
    stx $07d1
    sta $07d2
    lda stepslo
    jsr bcd2
    stx $07d3
    sta $07d4
    lda parhi
    jsr bcd2
    stx $07da
    sta $07db
    lda parlo
    jsr bcd2
    stx $07dc
    sta $07dd
    rts
decimal2:
    ldx #$30
.ten:
    cmp #10
    bcc .done
    sec
    sbc #10
    inx
    bne .ten
.done:
    ora #$30
    rts
bcd2:
    pha
    lsr
    lsr
    lsr
    lsr
    ora #$30
    tax
    pla
    and #15
    ora #$30
    rts

; Frame pacing via VIC raster (PAL/NTSC), no KERNAL IRQ.
frame:
.wait:
    lda $d012
    cmp #250
    bne .wait
.leave:
    lda $d012
    cmp #250
    beq .leave
    lda tone
    beq .frame_done
    dec tone
    bne .frame_done
    lda #$10
    sta $d404
.frame_done:
    rts
delay:
    jsr frame
    jsr frame
    jsr frame
    jsr frame
    rts
release:
    jsr frame
    jsr input
    bne release
    rts
beep:
    lda #$00
    sta $d400
    lda #$24
    sta $d401
    lda #$00
    sta $d405
    lda #$88
    sta $d406
    lda #$11
    sta $d404
    lda #6
    sta tone
    rts

; Keyboard matrix: only selected PA output is driven low;
; others are inputs. Joystick 2 read with PA inputs.
; Return A: 0 none, 1 up, 2 down, 3 left, 4 right,
; 5 fire / SPACE, 6 Q, 7 R.
input:
    lda #0
    sta $dc02
    sta $dc00
    lda $dc00
    eor #$ff
    and #$1f
    sta joy
    and #1
    bne .up
    lda joy
    and #2
    bne .down
    lda joy
    and #4
    bne .left
    lda joy
    and #8
    bne .right
    lda joy
    and #16
    bne .fire
    lda #2
    sta $dc02
    lda $dc01
    eor #$ff
    sta joy
    and #2         ; W, PA1 PB1
    bne .up
    lda joy
    and #$20       ; S, PA1 PB5
    bne .down
    lda joy
    and #4         ; A, PA1 PB2
    bne .left
    lda #4
    sta $dc02
    lda $dc01
    eor #$ff
    sta joy
    and #4         ; D, PA2 PB2
    bne .right
    lda joy
    and #2         ; R, PA2 PB1
    bne .restart
    lda #$80
    sta $dc02
    lda $dc01
    eor #$ff
    sta joy
    and #$10       ; SPACE, PA7 PB4
    bne .fire
    lda joy
    and #$40       ; Q, PA7 PB6
    bne .quit
    lda #0
    rts
.up:      lda #1
    rts
.down:    lda #2
    rts
.left:    lda #3
    rts
.right:   lda #4
    rts
.fire:    lda #5
    rts
.quit:    lda #6
    rts
.restart: lda #7
    rts

colors: !byte 12,11,7,2,5,1
glyphs:
    !byte $ff,$81,$bd,$bd,$81,$ff,$18,$18  ; wall
    !byte $00,$00,$00,$00,$10,$00,$00,$00  ; floor
    !byte $10,$38,$7c,$fe,$7c,$38,$10,$00  ; relay
    !byte $7e,$42,$5a,$5a,$5a,$42,$7e,$00  ; locked
    !byte $7e,$62,$52,$4a,$46,$42,$7e,$00  ; open
    !byte $18,$3c,$7e,$db,$ff,$5a,$24,$00  ; player
rowlow:
!for i,0,23 { !byte <($0400+i*40) }
rowhigh:
!for i,0,23 { !byte >($0400+i*40) }
hud:
!scr "s: 00/0 r: 0 m:  0000 par 0000 q:menu   "
victory:
!scr " all 63 sectors transmitted! "
menu_screen:
!scr "                                        "
!scr " ====================================== "
!scr "                                        "
!scr "        r e l a y   / /   5 0 4         "
!scr "          deep space recovery           "
!scr "                                        "
!scr "    63 sectors  /  504 relay vaults     "
!scr "                                        "
!scr "   recover 3 relays. unlock the exit.   "
!scr "   traverse each vault in par moves.    "
!scr "   every vault has a different maze.    "
!scr "                                        "
!scr " wasd or joystick 2  /  r: reset vault  "
!scr "                                        "
!scr "          sector   00 / 63              "
!scr "                                        "
!scr "    a/d or joystick to select sector    "
!scr "                                        "
!scr "         space or fire to enter         "
!scr "                                        "
!scr "                                        "
!scr "                                        "
!scr "                                        "
!scr "    q: return here    original 6510     "
!scr "                                        "
!fill 24,$20
!fill $d000-*, $ff
}
!fill $a000-*, $ff
