SECTIONS {
    . = 0x08D00000;
    .all : { *(.start) *(.text*) *(.rodata*) }
    /DISCARD/ : { *(.ARM.*) *(.comment) }
    .none : { *(.data*) *(.bss*) }
    ASSERT(SIZEOF(.none) == 0, "no variables: the module lives in ROM")
}
