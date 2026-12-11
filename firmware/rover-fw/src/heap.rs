//! Heap regions for esp-radio (BLE and Wi-Fi at once).
//!
//! The only `unsafe` in this binary lives inside `esp_alloc::heap_allocator!`, which registers a
//! static buffer with the global allocator once at boot.

/// Register the heap. Sizes follow Espressif's ESP32 coexistence example, as on the car:
/// 96 KiB of reclaimed bootloader RAM plus 24 KiB of internal RAM.
#[allow(unsafe_code)]
pub fn init() {
    esp_alloc::heap_allocator!(#[esp_hal::ram(reclaimed)] size: 96 * 1024);
    esp_alloc::heap_allocator!(size: 24 * 1024);
}

/// Log free and used heap (the 30 s housekeeping line).
pub fn log_stats() {
    log::info!(
        "heap: {} B used, {} B free",
        esp_alloc::HEAP.used(),
        esp_alloc::HEAP.free()
    );
}
