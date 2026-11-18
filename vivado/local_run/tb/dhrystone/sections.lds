/* activity-15: program at address 0 (PROGADDR_RESET of the default picorv32), 128 KiB memory. */
SECTIONS {
	.memory 0x0 : {
		start*(.text);
		*(.text*);
		*(*);
		end = .;
	}
}
