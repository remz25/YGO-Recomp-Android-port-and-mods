SECTIONS {
    . = 0x08DA0000;
    .all : { *(.start) *(.text*) *(.rodata*) }
    /DISCARD/ : { *(.ARM.*) *(.comment) }
    .none : { *(.data*) *(.bss*) }
    ASSERT(SIZEOF(.none) == 0, "no variables: the module lives in ROM")
    ASSERT(SIZEOF(.all) <= 0x8000, "make_patch.py lays shadow.toml down at 0x08DA8000")
}
