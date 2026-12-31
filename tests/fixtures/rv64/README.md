# A small RV64I program and the log of its reference run

`steps.S` has every kind of event of the trace contract. `steps.elf` is built from it, and `steps.spike.log` is
what Spike says it does, cut after the store that ends the program.

```sh
riscv64-elf-gcc -march=rv64i_zicsr -mabi=lp64 -mcmodel=medany -nostdlib -nostartfiles -static \
    -Wl,--build-id=none -Wl,--no-warn-rwx-segments -T link.ld steps.S -o steps.elf
riscv64-elf-strip -g steps.elf
spike --isa=rv64i_zicsr --priv=m -m0x80000000:0x10000 -l --log-commits --log=steps.spike.log steps.elf
```

The program ends in a loop, so stop Spike after a second.

| What | Which |
|---|---|
| Spike | `7d673bdd2582a39e39d128167c80d0e068124f5d` of github.com/riscv-software-src/riscv-isa-sim |
| Compiler | riscv64-elf-gcc (GCC) 16.2.0 |
| SHA-256 of `steps.elf` | `997c9ba02cf31378b5d9a638a072ca37fd70c5acddbe644382245957524dbde0` |
