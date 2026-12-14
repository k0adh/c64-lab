; ONE BREATH / 6510, stock C64. Build with ACME.
!to "one-breath.prg",cbm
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
ptr=$fb
cp=$fd
entry
 cld
 lda #0
 sta $d020
 sta $d021
 sta $d015
 sta high
 ldx #24
- sta sid,x
 dex
 bpl -
 lda #12
 sta sid+24
 lda #$19
 sta sid+5
 lda #$83
 sta sid+6
 lda #$18
 sta $d018
 lda $dc04
 ora #1
 sta seed
newgame
 lda #0
 sta score
 sta dive
 sta prev
 sta $c6
prepare
 inc dive
 lda #0
 sta depth
 sta loot
 sta phase
 sta clock
 lda #5
 sta lane
 lda #120
 sta air
 jsr clear
 ldx #9
- jsr random
 cmp #12
 bcs -
 sta obj,x
 dex
 bne -
 jsr background
 jsr redraw
 lda #0
 jsr message
ready
 jsr input
 cmp #81
 bne +
 jmp quit
+ cmp #83
 beq start
 cmp #17
 beq start
 cmp #50
 beq start
 cmp #32
 beq start
 jsr random
 jmp ready
start
 lda #1
 sta depth
 jsr collect
 jsr redraw
 lda #1
 jsr message
loop
 jsr frame
 jsr input
 cmp #81
 bne +
 jmp quit
+ ldx #11
- cmp keys,x
 beq move
 dex
 bpl -
 jmp tick
move
 txa
 and #3
 tax
 lda depth
 clc
 adc dy,x
 cmp #10
 bcs tick
 sta depth
 lda lane
 clc
 adc dx,x
 cmp #12
 bcs tick
 sta lane
 lda depth
 bne +
 jmp bank
+ jsr contact
 jsr redraw
tick
 inc clock
 lda clock
 cmp #6
 bcs +
 jmp loop
+
 lda #0
 sta clock
 lda #16
 sta sid+4
 dec air
 bne +
 jmp empty
+ jsr meter
 lda air
 cmp #30
 bne +
 lda #2
 jsr message
 lda #12
 jsr note
+ inc phase
 lda phase
 and #3
 beq +
 jmp loop
+
 ldx #2
swim
 lda obj,x
 clc
 adc flow,x
 cmp #12
 bcc +
 
 lda flow,x
 bpl right
 lda #11
 bne +
right
 lda #0
+ sta obj,x
 inx
 inx
 cpx #10
 bne swim
 jsr contact
 jsr redraw
 jmp loop
contact
 ldx depth
 lda lane
 cmp obj,x
 bne safe
 txa
 and #1
 bne collect
 pla
 pla
 lda #3
 jmp lost
safe
 rts
collect
 ldx depth
 lda lane
 cmp obj,x
 bne safe
 lda #255
 sta obj,x
 txa
 lsr
 adc loot
 sta loot
 asl
 clc
 adc #29
 jmp note
empty
 lda #4
lost
 jsr message
 lda #2
 sta $d020
 lda #5
 jsr note
 jmp result
bank
 jsr redraw
 lda loot
 clc
 adc score
 sta score
 cmp high
 bcc +
 sta high
+ jsr stats
 lda #5
 jsr message
 lda #5
 sta $d020
 lda #44
 jsr note
result
 jsr pause
 lda #0
 sta $d020
 sta $c6
 lda score
 cmp #30
 bcs won
 lda dive
 cmp #5
 beq failed
 jmp prepare
won
 lda #6
 jsr message
 lda #7
 sta $d020
 ldx #0
- lda tune,x
 jsr note
 jsr short
 inx
 cpx #6
 bne -
 jmp finish
failed
 lda #7
 jsr message
finish
 lda #0
 sta $c6
- jsr input
 cmp #81
 beq quit
 cmp #32
 beq +
 cmp #13
 bne -
+ lda #0
 sta $d020
 jmp newgame
quit
 lda #0
 sta sid+24
 lda #$14
 sta $d018
 lda #6
 sta $d021
 lda #14
 sta $d020
 lda #147
 jsr $ffd2
 rts
; read port 2 on edge, keyboard through KERNAL
input
 lda $dc00
 eor #255
 and #31
 cmp prev
 beq keyboard
 sta prev
 ldx #0
- lsr
 bcs found
 inx
 cpx #5
 bne -
keyboard
 jsr $ffe4
 cmp #0
 rts
found
 lda #0
 sta $c6
 lda joy,x
 rts
keys !text "WASD8426"
 !byte 145,157,17,29
joy !text "WSAD "
dy !byte 255,0,1,0
dx !byte 0,255,0,1
flow !byte 0,0,1,0,255,0,1,0,255
tune !byte 17,21,26,34,43,51
random
 lda seed
 asl
 bcc +
 eor #$1d
+ sta seed
 and #15
 rts
frame
 lda $d011
 bpl frame
- lda $d011
 bmi -
 rts
note
 pha
 lda #16
 sta sid+4
 pla
 sta sid+1
 lda #17
 sta sid+4
 rts
pause
 ldy #52
 !byte $2c
short
 ldy #8
- jsr frame
 dey
 bne -
 lda #16
 sta sid+4
 rts
clear
 ldx #0
 lda #0
 sta oldrow
 sta oldlane
- lda #32
 sta scr,x
 sta scr+256,x
 sta scr+512,x
 sta scr+744,x
 lda #3
 sta col,x
 sta col+256,x
 sta col+512,x
 sta col+744,x
 inx
 bne -
 rts
background
 ldx #39
- lda title,x
 sta scr,x
 lda #7
 sta col,x
 lda controls,x
 sta scr+960,x
 lda #15
 sta col+960,x
 dex
 bpl -
 ldx #0
- lda panel,x
 sta scr+107,x
 lda panel+13,x
 sta scr+227,x
 lda panel+26,x
 sta scr+347,x
 lda panel+39,x
 sta scr+467,x
 lda panel+52,x
 sta scr+587,x
 lda panel+65,x
 sta scr+707,x
 lda panel+78,x
 sta scr+827,x
 inx
 cpx #13
 bne -
 ldx #0
- lda #5
 sta col+227,x
 lda #7
 sta col+347,x
 lda #1
 sta col+107,x
 inx
 cpx #12
 bne -
 ldx #0
- lda #49
 clc
 adc rewards,x
 ldy rewardrow,x
 sta scr+rewardbase,y
 inx
 cpx #2
 bne -
 lda #51
 sta scr+480
 lda #52
 sta scr+640
 lda #53
 sta scr+800
 lda #0
 sta row
 sta column
- lda #5
 jsr put
 inc column
 lda column
 cmp #12
 bne -
 lda #1
 sta row
- lda #0
 sta column
 lda #7
 jsr put
 lda #11
 sta column
 lda #7
 jsr put
 inc row
 lda row
 cmp #10
 bne -
 lda #0
 sta column
 lda #9
 sta row
- lda #6
 jsr put
 inc column
 lda column
 cmp #12
 bne -
 lda #9
 sta column
 lda #9
 jsr put
 lda #9
 sta row
- ldx row
 lda obj,x
 sta column
 sta oldobj,x
 txa
 and #1
 beq +
 lda #2
 jsr put
+ dec row
 bne -
 jmp meter
rewardbase=160
rewardrow !byte 0,160
rewards !byte 0,1
redraw
 lda oldrow
 sta row
 lda oldlane
 sta column
 lda row
 bne +
 lda #5
 jmp restore
+ cmp #9
 bne +
 lda #6
 ldx column
 cpx #9
 bne restore
 lda #9
 bne restore
+ lda #0
 ldx column
 beq bubbles
 cpx #11
 bne restore
bubbles
 lda #7
restore
 jsr put
 lda #5
 sta column
 lda #0
 sta row
 lda #5
 jsr put
 lda #8
 sta row
- ldx row
 lda oldobj,x
 sta column
 lda #0
 ldy column
 beq +
 cpy #11
 bne edge
+ lda #7
edge
 jsr put
 ldx row
 lda obj,x
 sta oldobj,x
 sta column
 lda phase
 and #4
 lsr
 lsr
 clc
 adc #3
 jsr put
 dec row
 dec row
 bne -
 lda depth
 sta row
 sta oldrow
 lda lane
 sta column
 sta oldlane
 lda depth
 beq +
 lda #1
 jsr put
 lda #0
 sta row
 lda #5
 sta column
+ lda #8
 jsr put
stats
 lda dive
 ora #48
 sta scr+115
 lda score
 jsr digits
 sta scr+235
 stx scr+236
 lda loot
 jsr digits
 sta scr+355
 stx scr+356
 lda high
 jsr digits
 sta scr+835
 stx scr+836
 rts
digits
 ldx #48
- cmp #10
 bcc +
 sec
 sbc #10
 inx
 bne -
+ ora #48
 sta digit
 txa
 ldx digit
 rts
meter
 ldx #0
 lda #0
- cmp air
 pha
 lda #32
 bcs +
 lda #63
+ sta scr+507,x
 lda #3
 cpx #3
 bcs +
 lda #2
+ sta col+507,x
 pla
 clc
 adc #12
 inx
 cpx #10
 bne -
 rts
message
 asl
 asl
 asl
 asl
 asl
 tax
 ldy #0
- lda messages,x
 sta scr+924,y
 lda #1
 sta col+924,y
 inx
 iny
 cpy #32
 bne -
 rts
put
 asl
 asl
 tax
 ldy row
 lda column
 asl
 clc
 adc lo,y
 sta ptr
 sta cp
 lda hi,y
 adc #0
 sta ptr+1
 clc
 adc #$d4
 sta cp+1
 ldy #0
 jsr cell
 iny
 jsr cell
 ldy #40
 jsr cell
 iny
cell
 txa
 clc
 adc #64
 sta (ptr),y
 lda colors,x
 sta (cp),y
 inx
 rts
lo !for i,1,10 { !byte <(scr+1+i*80) }
hi !for i,1,10 { !byte >(scr+1+i*80) }
colors !byte 0,0,0,0,1,1,3,3,7,7,8,8,10,10,4,4,10,10,4,4,14,14,6,6,5,13,5,5,6,6,6,6,1,1,8,8,8,8,9,9
dive !byte 0
score !byte 0
loot !byte 0
high !byte 0
air !byte 0
clock !byte 0
phase !byte 0
depth !byte 0
lane !byte 0
column !byte 0
row !byte 0
oldrow !byte 0
oldlane !byte 0
digit !byte 0
seed !byte 0
prev !byte 0
obj !fill 10,0
oldobj !fill 10,0
title
 !scr "   * one breath *      pearl patrol     "
controls
 !scr "  8426 / wasd     joy 2       q quit    "
panel
 !scr "dive    0/5  "
 !scr "bank    00   "
 !scr "bag     00   "
 !scr "air          "
 !scr "goal    30   "
 !scr "up to bank   "
 !scr "best    00   "
messages
 !scr "     down or space to dive      "
 !scr "   avoid jellies / up for air   "
 !scr "     low air - surface now      "
 !scr "        stung - bag lost        "
 !scr "     out of air - bag lost      "
 !scr "         pearls banked          "
 !scr "  30 pearls - you win / space   "
 !scr "  tide is in - space to retry   "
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
!byte 0,0,0,0,0,0,0,0,24,24,24,24,0,24,24,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,24,90,60,126,60,90,24,0,24,24,126,24,24,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,126,0,0,0,0
!byte 0,0,0,0,0,56,56,0,6,6,12,24,48,96,96,0
!byte 60,102,110,126,118,102,60,0,24,56,24,24,24,24,60,0
!byte 60,102,6,12,24,48,126,0,124,6,6,60,6,6,124,0
!byte 12,28,60,108,126,12,12,0,126,96,96,124,6,6,124,0
!byte 60,96,96,124,102,102,60,0,126,6,12,24,48,48,48,0
!byte 60,102,102,60,102,102,60,0,60,102,102,62,6,6,60,0
!byte 0,56,56,0,56,56,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,126,126,126,126,126,126,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 3,7,15,31,16,22,16,15,192,224,240,248,8,104,8,255
!byte 3,31,59,103,6,12,28,60,192,248,220,230,96,48,56,60
!byte 0,0,1,3,5,7,3,129,0,0,128,192,224,224,192,129
!byte 192,240,127,53,26,15,3,0,3,15,254,92,184,240,192,0
!byte 7,31,60,119,111,255,231,102,224,248,252,254,255,255,231,102
!byte 63,73,137,145,82,68,32,16,252,146,145,17,34,68,136,0
!byte 7,31,60,119,111,255,231,102,224,248,252,254,255,255,231,102
!byte 63,73,36,34,17,8,1,2,252,146,74,73,41,145,2,4
!byte 0,0,24,60,231,129,0,0,0,0,24,60,231,129,0,0
!byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,1,33,33,41,41,57,9,0,2,2,10,10,46,40,38
!byte 137,73,123,43,127,255,222,255,42,170,186,254,255,223,253,255
!byte 0,0,0,0,0,0,0,0,0,0,0,48,72,72,48,0
!byte 0,0,32,0,0,0,0,0,0,0,0,0,0,0,0,0
!byte 0,0,0,0,1,3,7,15,128,192,224,240,248,252,254,255
!byte 0,0,255,127,63,31,0,0,128,128,255,254,252,248,0,0
!byte 0,6,6,6,7,7,6,15,0,0,0,0,224,240,144,248
!byte 8,255,219,255,127,63,63,127,199,255,109,255,254,252,255,255
