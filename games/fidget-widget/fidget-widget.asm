; Fidget Widget / ACME / stock C64 uppercase graphics mode
!to "fidget-widget.prg",cbm
*=$0801
!word link,10
!byte $9e
!text "2061"
!byte 0
link !word 0
*=$080d
s=$0400
c=$d800
p=$fb
 cld
 lda #0
 sta $d020
 sta $d021
 sta $d015
 sta level
 sta stars
 lda #$15
 sta $d018
 lda #0
 sta $c6
 ldx #0
clear
 lda #32
 sta s,x
 sta s+256,x
 sta s+512,x
 sta s+744,x
 lda #3
 sta c,x
 sta c+256,x
 sta c+512,x
 sta c+744,x
 inx
 bne clear
 ldx #39
- lda #64
 sta s+120,x
 sta s+800,x
 lda #6
 sta c+120,x
 sta c+800,x
 dex
 bpl -
!macro label .msg,.end,.row,.ink {
 ldx #.end-.msg-1
- lda .msg,x
 sta s+40*.row+(40-(.end-.msg))/2,x
 lda #.ink
 sta c+40*.row+(40-(.end-.msg))/2,x
 dex
 bpl -
}
 +label title,titleend,1,7
 +label hud,hudend,5,1
 +label hint,hintend,17,3
 +label help,helpend,18,14
 +label keys,keysend,22,1
 +label foot,footend,23,12
restart
 lda #0
 sta moves
 sta won
 lda level
 asl
 asl
 clc
 adc level
 tay
 ldx #0
- lda levels,y
 sta dials,x
 iny
 inx
 cpx #5
 bne -
draw
 lda level
 clc
 adc #1
 jsr digits
 stx s+207
 sta s+208
 stx s+217
 sta s+218
 lda moves
 jsr digits
 stx s+228
 sta s+229
 lda stars
 jsr digits
 stx s+236
 sta s+237
 lda #0
 sta idx
 sta sum
dial
 ldx idx
 lda start,x
 sta p
 lda #5
 sta p+1
 lda dials,x
 clc
 adc sum
 sta sum
 lda dials,x
 asl
 asl
 asl
 tax
 lda #0
 sta row
line
 lda shapes,x
 sta bits
 ldy #6
- lda #32
 lsr bits
 bcc +
 lda #160
+ sta (p),y
 dey
 bpl -
 lda p+1
 clc
 adc #$d4
 sta p+1
 ldy idx
 lda dials,y
 beq green
 lda inks,y
 bne paint
green lda #13
paint
 ldy #6
- sta (p),y
 dey
 bpl -
 lda p+1
 sec
 sbc #$d4
 sta p+1
 lda p
 clc
 adc #40
 sta p
 bcc +
 inc p+1
+ inx
 inc row
 lda row
 cmp #7
 bne line
 inc idx
 lda idx
 cmp #5
 bne dial
 +label nums,numsend,15,7
 lda sum
 beq solved
 +label keys,keysend,22,1
 jmp wait
solved
 inc won
 lda level
 clc
 adc #1
 cmp moves
 bne over
 inc stars
 lda stars
 jsr digits
 stx s+236
 sta s+237
 +label perfect,perfectend,22,13
 jmp wait
over
 +label good,goodend,22,7
wait
 jsr $ffe4
 beq wait
 cmp #82
 bne +
 lda won
 bne wait
 jmp restart
+ ldx won
 beq playing
 cmp #32
 bne wait
 inc level
 lda level
 cmp #15
 bne +
 lda #0
 sta level
 sta stars
+ jmp restart
playing
 sec
 sbc #49
 cmp #5
 bcs wait
 tax
 lda moves
 cmp #99
 bcs wait
 inc moves
 ldy left,x
 jsr turn
 txa
 tay
 jsr turn
 ldy right,x
 jsr turn
 jmp draw
turn
 lda dials,y
 clc
 adc #1
 and #3
 sta dials,y
 rts
digits
 ldx #48
- cmp #10
 bcc +
 sbc #10
 inx
 bne -
+ ora #48
 rts
; screen row 8 starts at $0540
start !byte 65,73,81,89,97
inks !byte 14,3,7,10,4
left !byte 4,0,1,2,3
right !byte 1,2,3,4,0
shapes
 !byte 8,28,62,127,28,28,28,0
 !byte 8,12,126,127,126,12,8,0
 !byte 28,28,28,127,62,28,8,0
 !byte 8,24,63,127,63,24,8,0
title !scr "* *   f i d g e t   w i d g e t   * *"
titleend
hud !scr " board 00    par 00   moves 00  ace 00  "
hudend
nums !scr " 1       2       3       4       5"
numsend
hint !scr "point all five arrows up"
hintend
help !scr "each turn spins both neighbours too"
helpend
keys !scr "   1-5 turn clockwise    r reset    "
keysend
perfect !scr "    ace!  on par    space / next    "
perfectend
good !scr "    locked in!      space / next    "
goodend
foot !scr "ends wrap around  /  15 boards"
footend
level !byte 0
stars !byte 0
moves !byte 0
won !byte 0
row !byte 0
idx !byte 0
bits !byte 0
sum !byte 0
dials !fill 5
levels !byte 3,3,3,0,0,3,0,3,2,2,3,1,2,2,3,3,0,1,0,0,1,2,0,1,1,2,1,2,1,0,0,2,0,3,2,3,2,0,2,1,0,1,3,0,1,2,2,1,3,2,0,1,2,3,1,0,0,1,1,2,0,0,0,1,0,0,0,3,3,0,3,3,3,3,3
