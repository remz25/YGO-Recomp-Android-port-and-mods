SECTIONS {
    . = 0x08BC0000;
    .all : { *(.start) *(.text*) *(.rodata*) }
    /DISCARD/ : { *(.ARM.*) *(.comment) }
    .none : { *(.data*) *(.bss*) }
    ASSERT(SIZEOF(.none) == 0, "no variables: the module lives in ROM, its memory is `room` in wwe.c")
    ASSERT(SIZEOF(.all) <= 0x10000, "too long")
}
