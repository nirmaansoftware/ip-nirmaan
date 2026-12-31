/* One memory at 0x80000000: code first, then data. `tohost` is where a program says that it has ended. */
OUTPUT_ARCH(riscv)
ENTRY(_start)
SECTIONS
{
  . = 0x80000000;
  .text : { *(.text.init) *(.text) }
  . = ALIGN(64);
  .data : { *(.data) }
  .tohost ALIGN(64) : { *(.tohost) }
  .bss ALIGN(8) : { *(.bss) }
  _end = .;
}
