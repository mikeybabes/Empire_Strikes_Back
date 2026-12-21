; ESB    SOUND CPU    /    selected 6809 dispatch paths
; Separate processor and address space. Sound board $FFF0 is the indexed
; word read by command $52. $9CA7 falls outside the supplied ROM windows.
; This excerpt makes no claim about bus mirroring or actual playback.

               org     $FC71
               ldy     #$FB7C                ; FC71 108EFB7C   $51 selects a descriptor for the common handler.
               jmp     $fc78                 ; FC75 7EFC78     

               org     $FDA8
               ldb     $0d                   ; FDA8 D60D       Queue consumer. Compare read and write indices.
               cmpb    $0c                   ; FDAA D10C       
               beq     $fdc7                 ; FDAC 2719       
               incb                          ; FDAE 5C         
               andb    #$1F                  ; FDAF C41F       
               stb     $0d                   ; FDB1 D70D       
               ldx     #$2020                ; FDB3 8E2020     The pending queue starts at $2020.
               ldb     b, x                  ; FDB6 E685       
               lbeq    $fdfc                 ; FDB8 10270040   Zero transfers to the reset path.
               cmpb    #$53                  ; FDBC C153       Compare with $53. BHI rejects values strictly greater.
               bhi     $fdc7                 ; FDBE 2207       
               ldx     #$FF4C                ; FDC0 8EFF4C     X = $FF4C. The two ABX operations add twice B.
               abx                           ; FDC3 3A         
               abx                           ; FDC4 3A         
               jsr     [, x]                 ; FDC5 AD94       Indirect handler. $52 indexes $FFF0.
               rts                           ; FDC7 39         
               ldb     $0c                   ; FDC8 D60C       Receive IRQ. The following code reads the command latch at $0800.
               ldx     #$2020                ; FDCA 8E2020     
               lda     $80                   ; FDCD 9680       
               bpl     $fddb                 ; FDCF 2A0A       
               lda     $0800                 ; FDD1 B60800     
               beq     $fdfc                 ; FDD4 2726       
               incb                          ; FDD6 5C         
               andb    #$1F                  ; FDD7 C41F       
               sta     b, x                  ; FDD9 A785       
               lda     $85                   ; FDDB 9685       
               bpl     $fde7                 ; FDDD 2A08       
               lda     #$06                  ; FDDF 8606       
               sta     $9f                   ; FDE1 979F       
               inc     $0b                   ; FDE3 0C0B       
               bvs     $fdfc                 ; FDE5 2915       
               lda     $80                   ; FDE7 9680       
               bpl     $fdf9                 ; FDE9 2A0E       
               lda     $85                   ; FDEB 9685       
               lda     $0800                 ; FDED B60800     
               beq     $fdfc                 ; FDF0 270A       
               incb                          ; FDF2 5C         
               andb    #$1F                  ; FDF3 C41F       
               sta     b, x                  ; FDF5 A785       
               bra     $fde7                 ; FDF7 20EE       
               stb     $0c                   ; FDF9 D70C       
               rti                           ; FDFB 3B         

               org     $FF4C
               fdb     $FD3A                 ; FF4C command $00 queue consumer handles zero separately
               fdb     $FBF3                 ; FF4E command $01 
               fdb     $DC05                 ; FF50 command $02 
               fdb     $D937                 ; FF52 command $03 
               fdb     $D93F                 ; FF54 command $04 
               fdb     $D947                 ; FF56 command $05 
               fdb     $D94F                 ; FF58 command $06 
               fdb     $D957                 ; FF5A command $07 
               fdb     $D95F                 ; FF5C command $08 
               fdb     $D967                 ; FF5E command $09 
               fdb     $D96F                 ; FF60 command $0A 
               fdb     $DA5A                 ; FF62 command $0B 
               fdb     $D977                 ; FF64 command $0C 
               fdb     $D981                 ; FF66 command $0D 
               fdb     $D989                 ; FF68 command $0E 
               fdb     $D991                 ; FF6A command $0F 
               fdb     $D999                 ; FF6C command $10 
               fdb     $D9A1                 ; FF6E command $11 
               fdb     $D9A9                 ; FF70 command $12 
               fdb     $DA7F                 ; FF72 command $13 
               fdb     $D9B1                 ; FF74 command $14 
               fdb     $D9B9                 ; FF76 command $15 
               fdb     $D9C1                 ; FF78 command $16 
               fdb     $D9C9                 ; FF7A command $17 
               fdb     $D9D1                 ; FF7C command $18 
               fdb     $D9D9                 ; FF7E command $19 
               fdb     $D9E1                 ; FF80 command $1A 
               fdb     $D9E9                 ; FF82 command $1B 
               fdb     $D9F1                 ; FF84 command $1C 
               fdb     $D9F9                 ; FF86 command $1D 
               fdb     $DA01                 ; FF88 command $1E 
               fdb     $DA0A                 ; FF8A command $1F 
               fdb     $DA12                 ; FF8C command $20 
               fdb     $DA1A                 ; FF8E command $21 
               fdb     $DA22                 ; FF90 command $22 
               fdb     $DA2A                 ; FF92 command $23 
               fdb     $DA32                 ; FF94 command $24 
               fdb     $DA3A                 ; FF96 command $25 
               fdb     $DA42                 ; FF98 command $26 
               fdb     $DA4A                 ; FF9A command $27 
               fdb     $DA52                 ; FF9C command $28 
               fdb     $DCCB                 ; FF9E command $29 
               fdb     $DBE4                 ; FFA0 command $2A 
               fdb     $DC26                 ; FFA2 command $2B 
               fdb     $DC68                 ; FFA4 command $2C 
               fdb     $DBC3                 ; FFA6 command $2D 
               fdb     $DC89                 ; FFA8 command $2E 
               fdb     $DD0D                 ; FFAA command $2F 
               fdb     $DCEC                 ; FFAC command $30 
               fdb     $DCAA                 ; FFAE command $31 
               fdb     $FBD0                 ; FFB0 command $32 
               fdb     $FBC2                 ; FFB2 command $33 
               fdb     $FBEC                 ; FFB4 command $34 
               fdb     $FB91                 ; FFB6 command $35 
               fdb     $FB98                 ; FFB8 command $36 
               fdb     $FBA6                 ; FFBA command $37 
               fdb     $FBDE                 ; FFBC command $38 
               fdb     $FBC9                 ; FFBE command $39 
               fdb     $FB9F                 ; FFC0 command $3A 
               fdb     $FBD7                 ; FFC2 command $3B 
               fdb     $FBBB                 ; FFC4 command $3C 
               fdb     $FBAD                 ; FFC6 command $3D 
               fdb     $FBB4                 ; FFC8 command $3E 
               fdb     $FB8A                 ; FFCA command $3F 
               fdb     $FBE5                 ; FFCC command $40 
               fdb     $FBFA                 ; FFCE command $41 
               fdb     $FC01                 ; FFD0 command $42 
               fdb     $FC08                 ; FFD2 command $43 
               fdb     $FC0F                 ; FFD4 command $44 
               fdb     $FC16                 ; FFD6 command $45 
               fdb     $FC1D                 ; FFD8 command $46 
               fdb     $FC24                 ; FFDA command $47 
               fdb     $FC2B                 ; FFDC command $48 
               fdb     $FC32                 ; FFDE command $49 
               fdb     $FC39                 ; FFE0 command $4A 
               fdb     $FC40                 ; FFE2 command $4B 
               fdb     $FC47                 ; FFE4 command $4C 
               fdb     $FC4E                 ; FFE6 command $4D 
               fdb     $FC55                 ; FFE8 command $4E 
               fdb     $FC5C                 ; FFEA command $4F 
               fdb     $FC63                 ; FFEC command $50 
               fdb     $FC71                 ; FFEE command $51 
               fdb     $9CA7                 ; FFF0 command $52 out-of-window word
               fdb     $FDFC                 ; FFF2 command $53 reset entry
