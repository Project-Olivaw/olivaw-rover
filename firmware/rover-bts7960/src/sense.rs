/// Load current from the voltage on a BTS7960 `IS` pin.
///
/// The chip sources `I_load / kILIS` out of `IS`; a resistor to ground turns that into a voltage.
/// `kILIS` is 8500 typical with a wide spread (datasheet), so this is a coarse reading: good for
/// "is this side stalled", not for measuring energy. Both half-bridges of a module report on their
/// own pin; the rover joins the two pins of a module, and only the half that sources current
/// (the high side that is on) contributes.
#[must_use]
pub const fn sense_ma(is_pin_mv: u32, kilis: u32, sense_ohm: u32) -> u32 {
    if sense_ohm == 0 {
        return 0;
    }
    // I_load [mA] = V [mV] / R [ohm] * kILIS
    (is_pin_mv as u64 * kilis as u64 / sense_ohm as u64) as u32
}
