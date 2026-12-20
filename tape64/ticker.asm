; TAPE/64 | SPY   -   PAL & NTSC, stock C64, ACME 0.96.4+
; Historical 5-minute bars. No disk or network access after loading.
!cpu 6510
!source "build/tables.inc"
scr = $0400
col = $d800
upperrow = scr+18*40
lowerrow = scr+19*40
tco = col+18*40
bco = col+19*40

src = $fb
ptr = $fd
* = $0801
!word basic_end
!word 10
!byte $9e
!text "2061"
!byte 0
basic_end !word 0
start
    sei
    lda #$7f
    sta $dc0d
    sta $dd0d
    lda $dc0d
    lda $dd0d
    lda #$35
    sta $01
    lda #<nmi
    sta $fffa
    lda #>nmi
    sta $fffb
    lda #$0b
    sta $d011
    lda #0
    sta $d015
    sta $d01a
    sta $d020
    sta $d021
    sta $dc03
    lda #$ff
    sta $dc02
    lda $dd00
    ora #3
    sta $dd00
    lda #8
    sta $d016
    lda #$18
    sta $d018
    ldx #0
.initscreen
    !for i, 0, 3 {
        lda initial+i*256,x
        sta scr+i*256,x
        lda initial+1024+i*256,x
        sta col+i*256,x
    }
    inx
    bne .initscreen
    ldx #24
    lda #0
.clearsid
    sta $d400,x
    dex
    bpl .clearsid
    lda #$04
    sta $d405
    lda #$53
    sta $d406
    lda #$07
    sta $d418
    lda #31             ; start at 12:10 ET with 32 completed bars
    sta idx
    lda #0
    sta day
    sta hold
    sta keyold
    sta warmup
    sta sound
    sta tone
    sta frame
    lda #2
    sta pace
    jsr date_axis
    jsr quote
    jsr redraw
    jsr prime
    jsr status
    lda #<irq
    sta $fffe
    lda #>irq
    sta $ffff
    lda #108
    sta $d012
    lda #0
    sta phase
    lda #$1b
    sta $d011
    asl $d019
    lda #1
    sta $d01a
    cli
wait
    lda frame
    beq wait
frame_start
    lda #0
    sta frame
    lda tone
    beq .keys
    dec tone
    bne .keys
    lda #$10
    sta $d404
.keys
    jsr keyboard
    beq .nobtn
    cmp keyold
    beq .tick
    sta keyold
    cmp #1
    bne .k2
    lda hold
    eor #1
    sta hold
    jsr status
    jmp wait
.k2
    cmp #2
    bne .k3
    asl pace
    lda pace
    cmp #8
    bcc .speedok
    lda #1
    sta pace
.speedok
    jsr status
    jmp wait
.k3
    cmp #3
    bne .k4
    jsr nextday
    jmp .resetbar
.k4
    cmp #4
    bne .k5
    jsr rewind
    jmp .resetbar
.k5
    cmp #5
    bne .k6
    lda #1
    sta hold
    jsr advance
    jsr status
.resetbar
    jsr quote
    jsr redraw
    jsr prime
    jmp wait
.k6
    lda sound
    eor #1
    sta sound
    jsr status
    jsr chirp
    jmp wait
.nobtn
    sta keyold
.tick
    lda hold
    beq .run
    jmp wait
.run
    lda warmup
    beq .live
    dec warmup
    jmp wait
.live
    lda fine
    sec
    sbc pace
    and #7
    sta fine
    bcc .move
    jmp wait
.move
    jsr slide
    lda cursor
    cmp #32
    bne .symbol
    lda #0
    sta cursor
.symbol
    ; All records start with the same yellow SPY and a blank.
    ; Change the quote as its first price digit enters the tape.
    cmp #7
    bne .feed
    jsr advance
    jsr quote
    jsr redraw
    lda idx
    cmp first
    bne .feed
    ; Don't mix the last close of one date into the next day's tape.
    jsr prime
    jmp wait
.feed
    ldx #39
    ldy cursor
    jsr putchar
    inc cursor
    jmp wait

; IRQ splits the VIC-II character generator twice, then returns to
; the header bank and wakes the main thread after the tape was drawn.
irq
    pha
    lda #1
    sta $d019
    lda phase
    beq .chartphase
    cmp #1
    beq .tapephase
    lda #8
    sta $d016
    lda #$18
    sta $d018
    lda #108
    sta $d012
    lda #0
    sta phase
    inc frame
    pla
    rti
.chartphase
    lda #$1a
    sta $d018
    lda #192
    sta $d012
    inc phase
    pla
    rti
.tapephase
    lda #$1c
    sta $d018
    lda fine
    sta $d016
    lda #212
    sta $d012
    inc phase
    pla
nmi
    rti

; Read selected columns of the CIA1 keyboard matrix. Each key triggers
; once per press. No function keys or numeric keypad required.
keyboard
    lda #$7f
    sta $dc00
    lda $dc01
    and #$10
    beq .space
    lda #$fd
    sta $dc00
    lda $dc01
    and #$20
    beq .s
    lda #$fb
    sta $dc00
    lda $dc01
    and #4
    beq .d
    lda $dc01
    and #2
    beq .r
    lda #$ef
    sta $dc00
    lda $dc01
    and #$80
    beq .n
    lda $dc01
    and #$10
    beq .m
    lda #0
    rts
.space lda #1
    rts
.s  lda #2
    rts
.d  lda #3
    rts
.r  lda #4
    rts
.n  lda #5
    rts
.m  lda #6
    rts
status
    lda pace
    ora #$30
    sta scr+24*40+8
    lda sound
    beq .silent
    lda #'N'
    sta scr+24*40+23
    lda #32
    sta scr+24*40+24
    jmp .state
.silent
    lda #'F'
    sta scr+24*40+23
    sta scr+24*40+24
.state
    ldy #7
    lda hold
    beq .playing
.paused
    lda paused,y
    sta scr+31,y
    lda #7
    sta col+31,y
    dey
    bpl .paused
    ldy #4
.resume
    lda playkey,y
    sta scr+22*40+6,y
    dey
    bpl .resume
    rts
.playing
    lda playing,y
    sta scr+31,y
    lda #13
    sta col+31,y
    dey
    bpl .playing
    ldy #4
.pause
    lda pausekey,y
    sta scr+22*40+6,y
    dey
    bpl .pause
    rts
playkey !text "PLAY "
pausekey !text "PAUSE"

advance
    inc idx
    ldx day
    lda idx
    cmp ends,x
    beq nextday
    rts
nextday
    inc day
    lda day
    cmp #3
    bcc .valid
    lda #0
    sta day
.valid
    jsr date_axis
rewind
    ldx day
    lda starts,x
    sta idx
    rts
date_axis
    ldx day
    lda dateslo,x
    sta ptr
    lda dateshi,x
    sta ptr+1
    ldy #10
.copydate
    lda (ptr),y
    sta scr+14,y
    dey
    bpl .copydate
    lda axeslo,x
    sta ptr
    lda axeshi,x
    sta ptr+1
    ldy #5
.range
    lda (ptr),y
    sta scr+8*40+34,y
    dey
    bpl .range
    ldy #11
.middle
    lda (ptr),y
    sta scr+12*40+34-6,y
    dey
    cpy #6
    bcs .middle
    ldy #17
.low
    lda (ptr),y
    sta scr+15*40+34-12,y
    dey
    cpy #12
    bcs .low
    rts
dateslo !byte <date0,<date1,<date2
dateshi !byte >date0,>date1,>date2
axeslo !byte <axis0,<axis1,<axis2
axeshi !byte >axis0,>axis1,>axis2
starts !byte 0,78,156
ends !byte 78,156,234

!macro digit .from,.pos {
    ldy .from,x
    lda big0,y
    sta .pos
    lda big1,y
    sta .pos+1
    lda big2,y
    sta .pos+2
    lda big3,y
    sta .pos+40
    lda big4,y
    sta .pos+41
    lda big5,y
    sta .pos+42
    lda big6,y
    sta .pos+80
    lda big7,y
    sta .pos+81
    lda big8,y
    sta .pos+82
    lda big9,y
    sta .pos+120
    lda big10,y
    sta .pos+121
    lda big11,y
    sta .pos+122
}
quote
    ldx idx
    +digit digits0,scr+90
    +digit digits1,scr+93
    +digit digits2,scr+96
    +digit digits3,scr+100
    +digit digits4,scr+103
    lda sign0,x
    ldy #6
.shade
    sta col+3*40+32,y
    sta col+4*40+32,y
    dey
    bpl .shade
    sta col+3*40+28
    sta col+3*40+29
    sta col+4*40+28
    sta col+4*40+29
    lda arrow0,x
    sta scr+3*40+28
    lda arrow1,x
    sta scr+3*40+29
    lda arrow2,x
    sta scr+4*40+28
    lda arrow3,x
    sta scr+4*40+29
    !for i,0,5 {
        lda chg0+256*i,x
        sta scr+3*40+32+i
        lda ohl0+256*i,x
        sta scr+6*40+5+i
        lda ohl6+256*i,x
        sta scr+6*40+19+i
        lda ohl12+256*i,x
        sta scr+6*40+33+i
    }
    !for i,0,6 {
        lda pct0+256*i,x
        sta scr+4*40+32+i
    }
    !for i,0,4 {
        lda when0+256*i,x
        sta scr+16*40+32+i
        lda start0+256*i,x
        sta scr+16*40+i
    }
    lda count0,x
    sta scr+24*40+32
    lda count1,x
    sta scr+24*40+33
    lda tickcol0,x
    sta current_ink
    txa
    lsr
    lsr
    lsr
    ora #>print_data
    sta src+1
    txa
    asl
    asl
    asl
    asl
    asl
    sta src
    ; two pitches, tiny envelope, deliberately silent by default
chirp
    lda sound
    beq .quiet
    lda #$10
    sta $d404
    lda #$29
    ldx current_ink
    cpx #13
    beq .freq
    lda #$1a
.freq
    sta $d401
    lda #$11
    sta $d404
    lda #3
    sta tone
.quiet
    rts

; A column is one completed candle. Stop at the session boundary.
redraw
    ldx day
    lda starts,x
    sta first
    ldx idx
    ldy #32
.candle
    !for i,0,7 {
        lda candle0+256*i,x
        sta scr+(8+i)*40,y
        lda candle8+256*i,x
        sta col+(8+i)*40,y
    }
    dey
    bmi .done
    cpx first
    beq .blank
    dex
    jmp .candle
.blank
    !for i,0,7 {
        lda emptybar+i
        sta scr+(8+i)*40,y
    }
    lda #11
    !for i,0,7 { sta col+(8+i)*40,y }
    dey
    bpl .blank
.done
bars_ready
    rts

; $d016 does the sub-character part of the motion. Shift a column
; only on a wrap, below the visible ticker, to avoid screen tears.
slide
    ldx #0
.shift
    lda upperrow+1,x
    sta upperrow,x
    lda lowerrow+1,x
    sta lowerrow,x
    lda tco+1,x
    sta tco,x
    lda bco+1,x
    sta bco,x
    inx
    cpx #39
    bcc .shift
    rts
prime
    lda #0
    sta fine
    ldx #39
.wipe
    sta upperrow,x
    sta lowerrow,x
    dex
    bpl .wipe
    ldy #0
    ldx #8
.put
    jsr putchar
    inx
    iny
    cpy #32
    bne .put
    sty cursor
    lda #20
    sta warmup
    rts
putchar
    lda (src),y
    sta upperrow,x
    ora #128
    sta lowerrow,x
    lda tape_ink,y
    bne .color
    lda current_ink
.color
    sta tco,x
    sta bco,x
    rts
idx !byte 0
day !byte 0
hold !byte 0
keyold !byte 0
sound !byte 0
tone !byte 0
frame !byte 0
phase !byte 0
pace !byte 0
fine !byte 0
cursor !byte 0
current_ink !byte 0
first !byte 0
warmup !byte 0
!source "build/constants.inc"
initial !binary "build/screen.bin"
code_end
!if * > $2000 { !error "Code overlaps character data" }
* = $2000
!binary "build/hud.bin"
!binary "build/chart.bin"
!binary "build/ticker.bin"
!binary "build/bars.bin"
* = print_data
!binary "build/tape.bin"
!if * > $a000 { !error "Keep PRG below BASIC ROM" }
