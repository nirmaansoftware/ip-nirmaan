# Every kind of event of the trace contract in a short RV64I program: results, words that sign extend, loads and stores of
# every size, taken and untaken branches with a store on the wrong path, a trap for each cause a test can make at will.
        .option norelax
        .section .text.init
        .globl _start
_start:
        .irp r, 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31
        li      x\r, 0
        .endr
        la      t0, trap
        csrw    mtvec, t0
        la      s0, data
        la      s1, device

# The example of the roadmap: a load, an independent add, an add that needs both, a taken branch over a store.
        ld      x5, 0(s0)
        addi    x6, x0, 3
        add     x7, x5, x6
        beq     x7, x7, target
        sd      x7, 0(s1)               # wrong path: must never leave the core
target: addi    x8, x7, 1

        la      s0, data
        li      a0, 0x123456789abcdef0
        li      a1, -77
        add     a2, a0, a1
        sub     a3, a0, a1
        sll     a4, a0, a1
        srl     a5, a0, a1
        sra     a6, a1, a0
        slt     a7, a1, a0
        sltu    s2, a1, a0
        xor     s3, a0, a1
        or      s4, a0, a1
        and     s5, a0, a1
        slti    s6, a1, -76
        sltiu   s7, a1, -78
        xori    s8, a0, -1
        ori     s9, a0, 0x55
        andi    s10, a0, 0x7f0
        slli    s11, a0, 33
        srli    t3, a1, 33
        srai    t4, a1, 3
        addiw   t5, a0, 16
        addw    t6, a0, a1
        subw    a2, a0, a1
        sllw    a3, a0, a1
        srlw    a4, a1, a0
        sraw    a5, a1, a0
        slliw   a6, a0, 4
        srliw   a7, a1, 4
        sraiw   s2, a1, 4
        lui     s3, 0x80000
        auipc   s4, 0x12345
        addi    x0, a0, 1               # writes no register

        sd      a0, 8(s0)
        sw      a0, 20(s0)
        sh      a0, 30(s0)
        sb      a0, 37(s0)
        ld      a2, 8(s0)
        lw      a3, 12(s0)
        lwu     a4, 8(s0)
        lh      a5, 8(s0)
        lhu     a6, 10(s0)
        lb      a7, 8(s0)
        lbu     s2, 15(s0)

        bne     a0, a0, fail
        blt     a0, a1, fail
        bge     a1, a0, fail
        bltu    a1, a0, fail
        bgeu    a0, a1, fail
        bne     a0, a1, 1f
        j       fail
1:      blt     a1, a0, 1f
        j       fail
1:      bge     a0, a1, 1f
        j       fail
1:      bltu    a0, a1, 1f
        j       fail
1:      bgeu    a1, a0, 1f
        j       fail
1:      jal     ra, 1f
        j       2f
1:      jalr    t0, 0(ra)
2:      li      a1, 3
2:      addi    a1, a1, -1
        bnez    a1, 2b
        fence

        ecall
        ebreak
        .word   0xffffffff              # no instruction
        li      a0, 1
        j       done
fail:   li      a0, 3
done:   la      t0, tohost
        sd      a0, 0(t0)
        j       .

        .balign 4
trap:   csrr    t1, mcause
        csrr    t2, mepc
        addi    t2, t2, 4
        csrw    mepc, t2
        mret

        .data
        .balign 64
data:   .dword  7, 0, 0, 0, 0, 0, 0, 0
device: .dword  0x5555555555555555

        .section .tohost, "aw", @progbits
        .balign 64
        .globl  tohost, fromhost
tohost: .dword  0
        .balign 64
fromhost: .dword 0
