/* Three ESP32 ROM functions that the Bluetooth controller library of esp-radio 1.0.0-beta.1
 * (esp-wifi-sys-esp32 0.3.0, libbtdm_app.a) calls and that esp-rom-sys 0.1.5 does not export.
 * Without them the binary does not link ("undefined reference to ld_iscan_evt_start_cbk").
 *
 * The addresses are copied from Espressif's esp-rom-sys 0.1.6, ld/esp32/rom/esp32.rom.ld, lines
 * 678, 781 and 788. That release needs Rust 1.100, newer than the esp toolchain this repository
 * builds with (1.97). PROVIDE only defines a symbol nobody else defines, so this file becomes
 * a no-op the day the esp-* set is bumped past esp-rom-sys 0.1.6: delete it then.
 *
 * Not run on hardware: the firmware has only been compiled. */
PROVIDE ( ld_pscan_evt_start_cbk = 0x4003e924 );
PROVIDE ( ld_iscan_evt_start_cbk = 0x4003b58c );
PROVIDE ( ld_page_evt_start_cbk = 0x4003cf40 );
