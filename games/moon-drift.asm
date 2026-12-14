; MOON DRIFT / ACME. Stock C64, normal BASIC memory map.
!to "moon-drift.prg",cbm
*=$0801
!word link,10
!byte $9e
!text "2061"
!byte 0
link !word 0
*=$080d
scr=$0400
col=$d800
sid=$d400
map=$4000
ptr=$fb
cp=$fd
entry
 cld
 lda #0
 sta $d020
 sta $d021
 sta $d015
 sta level
 sta best
 ldx #24
- sta sid,x
 dex
 bpl -
 lda #12
 sta sid+24
 lda #9
 sta sid+5
 lda #$62
 sta sid+6
 lda #$18
 sta $d018
restart
 jsr clear
 lda #0
 sta moves
 sta ptr
 lda level
 clc
 adc #$30
 sta ptr+1
 ldy #159
- lda (ptr),y
 sta map,y
 dey
 cpy #255
 bne -
 ldx level
 lda startpos,x
 sta pos
 lda counts,x
 sta gems
 ldx #0
drawloop
 lda map,x
 jsr draw
 inx
 cpx #160
 bne drawloop
 jsr ship
 jsr hud
 jmp wait
level !byte 0
pos !byte 0
gems !byte 0
moves !byte 0
best !byte 0
delta !byte 0
newpos !byte 0
steps !byte 0
dirs !byte 240,255,16,1
wait
 jsr $ffe4
 beq wait
 cmp #82
 beq restart
 cmp #81
 bne select
 jmp quit
select
 ldx #3
- cmp ascii,x
 beq thrust
 dex
 bpl -
 jmp wait
ascii !text "WASD"
thrust
 lda dirs,x
 sta delta
 lda #0
 sta steps
glide
 lda pos
 clc
 adc delta
 tax
 lda map,x
 cmp #1
 beq wait
 stx newpos
 lda steps
 bne moving
 lda moves
 cmp #$99
 beq +
 sed
 clc
 adc #1
 cld
 sta moves
+ jsr stats
 lda #9
 jsr ping
moving
 inc steps
 ldx pos
 lda map,x
 jsr draw
 ldx newpos
 stx pos
 lda map,x
 cmp #2
 bne checkgate
 lda #0
 sta map,x
 dec gems
 lda #46
 jsr ping
 jsr stats
 lda gems
 bne checkgate
 ldx level
 lda gatepos,x
 tax
 lda #3
 jsr draw
checkgate
 jsr ship
 jsr delay
 lda gems
 bne more
 ldx pos
 lda map,x
 cmp #3
 beq landed
more
 jmp glide
landed
 ldx level
 lda moves
 cmp pars,x
 bne +
 inc best
+ lda #34
 jsr ping
 jsr delay
 lda #51
 jsr ping
 jsr delay
 inc level
 lda level
 cmp #8
 beq win
 jmp restart
win
 jsr clear
 ldx #0
- lda finale,x
 sta scr+407,x
 lda #7
 sta col+407,x
 lda again,x
 sta scr+567,x
 lda #3
 sta col+567,x
 inx
 cpx #26
 bne -
 lda best
 ora #48
 sta scr+426
finish
 jsr $ffe4
 cmp #81
 beq quit
 cmp #13
 bne finish
 jmp entry
quit
 lda #0
 sta sid+24
 lda #$14
 sta $d018
 lda #14
 sta $d020
 lda #6
 sta $d021
 lda #147
 jsr $ffd2
 rts
finale !scr "home safe / on par 0 of 8 "
again !scr "return to fly / q to quit "
ping
 pha
 lda #16
 sta sid+4
 pla
 sta sid+1
 lda #17
 sta sid+4
 rts
delay
 ldy #4
frame
 lda $d011
 bpl frame
- lda $d011
 bmi -
 dey
 bne frame
 lda #16
 sta sid+4
 rts
clear
 ldx #0
- lda #32
 sta scr,x
 sta scr+256,x
 sta scr+512,x
 sta scr+744,x
 lda #14
 sta col,x
 sta col+256,x
 sta col+512,x
 sta col+744,x
 inx
 bne -
 rts
ship
 ldx pos
 lda #4
draw
 stx saved
 cmp #3
 bne +
 ldy gems
 bne +
 lda #5
+ cmp #0
 bne shape
 txa
 and #7
 bne +
 lda #7
 bne shape
+ lda #6
shape
 asl
 asl
 sta tile
 txa
 lsr
 lsr
 lsr
 lsr
 tay
 txa
 and #15
 asl
 clc
 adc rowlo,y
 sta ptr
 sta cp
 lda rowhi,y
 adc #0
 sta ptr+1
 clc
 adc #$d4
 sta cp+1
 ldx tile
 ldy #0
 jsr cell
 iny
 jsr cell
 ldy #40
 jsr cell
 iny
 jsr cell
 ldx saved
 rts
cell
 txa
 clc
 adc #64
 sta (ptr),y
 lda colors,x
 sta (cp),y
 inx
 rts
colors !byte 0,0,0,0,14,14,6,6,1,7,7,8,2,2,2,2,1,1,8,8,5,5,5,5,0,0,0,11,12,0,0,0
tile !byte 0
saved !byte 0
rowlo !for i,1,10 { !byte <(scr+i*80) }
rowhi !for i,1,10 { !byte >(scr+i*80) }
hud
 ldx #0
- lda banner,x
 sta scr,x
 lda #3
 sta col,x
 lda hint,x
 sta scr+920,x
 lda #15
 sta col+920,x
 inx
 cpx #40
 bne -
 ldx #0
- lda labels,x
 sta scr+153,x
 lda labels+7,x
 sta scr+353,x
 lda labels+14,x
 sta scr+553,x
 lda labels+21,x
 sta scr+753,x
 inx
 cpx #7
 bne -
 ldx level
 txa
 clc
 adc #49
 sta scr+235
 lda #47
 sta scr+236
 lda #56
 sta scr+237
 lda pars,x
 jsr digits
 sta scr+836
 stx scr+835
 lda #7
 sta col+436
 lda #1
 sta col+635
 sta col+636
stats
 lda gems
 ora #48
 sta scr+436
 lda moves
 jsr digits
 sta scr+636
 stx scr+635
 rts
digits
 pha
 lsr
 lsr
 lsr
 lsr
 ora #48
 tax
 pla
 and #15
 ora #48
 rts
banner !scr "  moon drift    /   collect then dock   "
hint !scr "  wasd thrust     r retry     q quit    "
labels !scr "sector  gems   moves   par  "
*=$2000
!byte 0,0,0,0,0,0,0,0,60,102,102,126,102,102,102,0
!byte 124,102,102,124,102,102,124,0,62,96,96,96,96,96,62,0
!byte 124,102,102,102,102,102,124,0,126,96,96,124,96,96,126,0
!byte 126,96,96,124,96,96,96,0,62,96,96,126,102,102,62,0
!byte 102,102,102,126,102,102,102,0,60,24,24,24,24,24,60,0
!byte 30,12,12,12,108,108,56,0,102,108,120,112,120,108,102,0
!byte 96,96,96,96,96,96,126,0,102,126,126,126,102,102,102,0
!byte 102,118,126,110,102,102,102,0,60,102,102,102,102,102,60,0
!byte 124,102,102,124,96,96,96,0,60,102,102,102,126,108,62,0
!byte 124,102,102,124,120,108,102,0,62,96,96,60,6,6,124,0
!byte 126,24,24,24,24,24,24,0,102,102,102,102,102,102,60,0
!byte 102,102,102,102,102,60,24,0,102,102,102,126,126,126,60,0
!byte 102,102,60,24,60,102,102,0,102,102,60,24,24,24,24,0
!byte 126,6,12,24,48,96,126,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,126,0,0,0,0
!byte 0,0,0,0,0,56,56,0,6,6,12,24,48,96,96,0
!byte 60,102,110,126,118,102,60,0,24,56,24,24,24,24,60,0
!byte 60,102,6,12,24,48,126,0,124,6,6,60,6,6,124,0
!byte 12,28,60,108,126,12,12,0,126,96,96,124,6,6,124,0
!byte 60,96,96,124,102,102,60,0,126,6,12,24,48,48,48,0
!byte 60,102,102,60,102,102,60,0,60,102,102,62,6,6,60,0
!byte 0,56,56,0,56,56,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 127,191,208,192,196,192,192,192,254,253,3,3,3,3,3,3
!byte 192,192,192,192,192,223,191,127,3,3,3,3,11,255,253,254
!byte 0,1,3,7,13,25,49,127,0,128,192,224,240,248,252,254
!byte 63,31,15,7,3,1,0,0,252,248,240,224,192,128,0,0
!byte 63,96,192,128,137,133,131,129,252,6,3,1,145,161,193,129
!byte 129,131,133,137,128,192,96,63,129,193,161,145,1,3,6,252
!byte 0,1,3,7,6,12,12,47,0,128,192,224,96,48,48,244
!byte 111,255,231,195,130,2,1,0,246,255,231,195,65,64,128,0
!byte 63,96,192,128,128,129,131,135,252,6,3,1,1,129,193,225
!byte 143,129,129,128,128,192,96,63,241,129,129,1,1,3,6,252
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,16,0,0,0,0
!byte 0,0,4,14,4,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
startpos !byte 46,58,140,50,84,140,131,141
gatepos !byte 134,132,69,61,27,130,43,133
counts !byte 2,3,3,4,4,5,5,6
pars !byte 3,5,7,9,17,19,22,25
*=$3000
!align 255,0
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!byte 1,1,1,0,0,0,1,0,0,0,0,0,0,0,0,1
!byte 1,0,0,0,0,0,2,0,0,0,0,0,0,0,0,1
!byte 1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,1
!byte 1,0,0,0,0,0,0,1,0,1,1,1,0,0,0,1
!byte 1,0,0,0,0,0,1,0,1,1,0,0,1,0,1,1
!byte 1,0,0,0,0,0,0,0,1,0,1,0,0,0,0,1
!byte 1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1
!byte 1,0,0,0,2,0,3,0,0,0,0,0,0,0,0,1
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!align 255,0
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!byte 1,0,0,0,0,1,0,0,1,0,1,0,0,0,0,1
!byte 1,0,1,0,0,0,0,0,0,0,1,1,0,0,0,1
!byte 1,1,1,0,0,0,0,0,0,0,0,0,0,1,0,1
!byte 1,0,1,0,2,1,0,0,0,0,0,0,2,1,0,1
!byte 1,1,1,0,0,0,0,0,0,0,0,1,0,0,1,1
!byte 1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1
!byte 1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1
!byte 1,0,0,1,3,0,0,2,0,0,0,0,0,0,0,1
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!align 255,0
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!byte 1,0,0,1,1,0,0,0,0,2,0,0,0,0,0,1
!byte 1,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1
!byte 1,1,0,0,0,0,0,0,0,0,0,1,0,0,0,1
!byte 1,0,0,0,0,3,1,0,0,0,0,0,0,0,0,1
!byte 1,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1
!byte 1,0,0,0,0,0,0,0,0,0,0,0,0,1,0,1
!byte 1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1
!byte 1,0,0,0,0,0,2,2,0,0,0,0,0,0,1,1
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!align 255,0
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!byte 1,0,1,0,0,2,0,0,0,0,0,0,0,0,1,1
!byte 1,0,0,1,0,0,0,0,0,0,0,0,0,0,0,1
!byte 1,1,0,0,0,0,1,0,0,0,0,0,0,3,1,1
!byte 1,0,1,0,0,0,0,1,0,0,0,0,1,2,0,1
!byte 1,0,1,0,0,0,0,0,1,0,1,0,0,0,0,1
!byte 1,0,0,0,1,2,1,0,0,0,0,0,0,0,2,1
!byte 1,0,0,0,1,0,0,0,0,0,1,0,0,0,0,1
!byte 1,0,1,0,0,1,0,0,0,1,0,1,0,0,0,1
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!align 255,0
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!byte 1,0,0,1,0,0,0,1,0,0,2,3,2,0,1,1
!byte 1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1
!byte 1,1,1,0,0,1,1,0,0,1,0,0,0,0,0,1
!byte 1,0,0,1,0,0,0,0,0,0,0,0,0,0,0,1
!byte 1,1,0,1,0,0,0,0,0,1,0,0,0,0,0,1
!byte 1,1,1,0,1,0,0,0,0,2,0,0,0,0,0,1
!byte 1,2,0,0,0,0,0,0,0,0,0,0,0,1,0,1
!byte 1,0,0,0,0,0,0,0,0,0,1,1,0,0,0,1
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!align 255,0
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!byte 1,1,0,0,0,0,1,0,0,2,0,0,1,0,0,1
!byte 1,0,0,2,1,1,0,0,1,0,0,0,0,0,0,1
!byte 1,2,0,0,0,0,1,0,0,0,0,0,0,0,0,1
!byte 1,0,0,0,1,0,0,0,0,0,0,2,0,0,0,1
!byte 1,2,0,0,0,1,0,0,0,1,0,1,0,0,0,1
!byte 1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1
!byte 1,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1
!byte 1,0,3,0,1,0,0,0,0,1,0,0,0,0,0,1
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!align 255,0
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!byte 1,0,0,1,0,0,1,0,0,1,1,0,2,0,1,1
!byte 1,0,0,0,0,0,0,1,0,1,0,3,1,2,0,1
!byte 1,0,0,1,0,0,0,0,0,0,0,0,0,0,1,1
!byte 1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1
!byte 1,2,0,0,0,1,0,1,1,1,0,0,1,0,0,1
!byte 1,1,1,0,0,0,0,0,0,0,0,0,0,2,1,1
!byte 1,0,0,0,1,0,1,0,0,0,0,0,1,1,0,1
!byte 1,1,0,0,1,1,0,1,0,0,0,0,2,0,0,1
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!align 255,0
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
!byte 1,0,0,0,0,0,1,1,2,1,0,0,0,2,0,1
!byte 1,0,0,0,0,0,0,0,0,0,0,0,1,1,0,1
!byte 1,2,0,0,0,0,0,0,0,0,0,0,0,2,0,1
!byte 1,0,0,0,0,0,0,0,0,0,0,1,1,0,0,1
!byte 1,0,0,1,0,0,0,1,0,0,0,0,0,0,0,1
!byte 1,1,0,1,1,0,0,2,0,0,0,0,0,0,2,1
!byte 1,0,0,0,1,1,0,0,0,0,1,1,0,0,0,1
!byte 1,0,0,0,0,3,1,0,0,0,0,0,0,0,1,1
!byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1

