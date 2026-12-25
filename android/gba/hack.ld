SECTIONS {
    . = 0x08DC0000;
    .all : { *(.start) *(.text*) *(.rodata*) }
    /DISCARD/ : { *(.ARM.*) *(.comment) }
    .none : { *(.data*) *(.bss*) }
    ASSERT(SIZEOF(.none) == 0, "no variables: the module lives in ROM, its memory is `state` in hack.c")
    ASSERT(SIZEOF(.all) <= 0x10000, "too long")
}
