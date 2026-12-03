// Box.asm  -  Roll No. 2501730095, K = 95
// Start address = 16384 + 32*95 = 19424  (row 95)
// Height = 20 rows, Width = 16 * ((95 mod 4) + 1) = 64 pixels = 4 words
// Key pressed -> black box, key released -> box disappears 

(MAIN_LOOP)
    @KBD
    D=M
    @PRESSED
    D;JNE
    @color
    M=0
    @DRAW
    0;JMP
(PRESSED)
    @color
    M=-1

(DRAW)
    @19424
    D=A
    @addr
    M=D
    @20
    D=A
    @rows
    M=D

(ROW_LOOP)
    @4
    D=A
    @cols
    M=D
    @addr
    D=M
    @p
    M=D

(COL_LOOP)
    @color
    D=M
    @p
    A=M
    M=D
    @p
    M=M+1
    @cols
    MD=M-1
    @COL_LOOP
    D;JGT

    @addr
    D=M
    @32
    D=D+A
    @addr
    M=D
    @rows
    MD=M-1
    @ROW_LOOP
    D;JGT

    @MAIN_LOOP
    0;JMP
