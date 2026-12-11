//! RPLIDAR C1 on UART1: starts and stops on `LIDAR_CTL`, pumps bytes into rotations, deskews each
//! rotation with the estimated twist and publishes it to `SCANS` (drop-oldest).

use embassy_futures::select::{Either, select};
use esp_hal::Async;
use esp_hal::uart::{RxError, Uart};
use olivaw_lidar_pump::{FrameAssembler, Pump, scan_request, stop_request};
use olivaw_proto::{Flags, LinkState, ScanFrame};
use rover_deskew::{Motion, deskew_point, is_worth_it};

use crate::config;
use crate::shared::{LIDAR_CTL, SCANS, now_ms, with_state};

/// Bytes read per wake-up (twice the FIFO).
const CHUNK: usize = 256;

/// Owns the lidar UART.
#[embassy_executor::task]
pub async fn run(mut uart: Uart<'static, Async>) {
    let mut pump = Pump::new();
    let mut frames = FrameAssembler::new();
    let mut buf = [0u8; CHUNK];
    let mut last_frame_ms: Option<u32>;

    loop {
        set_link(LinkState::Off);
        if !LIDAR_CTL.wait().await {
            continue;
        }

        set_link(LinkState::Starting);
        if let Err(e) = uart.write_async(scan_request().bytes()).await {
            log::error!("lidar: cannot send SCAN: {e:?}");
            set_link(LinkState::Fault);
            continue;
        }
        pump.start();
        frames.reset();
        last_frame_ms = None;
        log::info!(
            "lidar: scanning (deskew {})",
            if config::DESKEW_SCANS { "on" } else { "off" }
        );

        loop {
            match select(uart.read_async(&mut buf), LIDAR_CTL.wait()).await {
                Either::First(Ok(n)) => {
                    let now = now_ms();
                    pump.push(&buf[..n], |node| {
                        if let Some(mut frame) = frames.push(node, now) {
                            let period_s = rotation_period_s(last_frame_ms.replace(frame.t_ms), frame.t_ms);
                            if config::DESKEW_SCANS {
                                deskew(&mut frame, period_s);
                            }
                            publish(frame);
                        }
                    });
                    if pump.is_streaming() {
                        set_link(LinkState::Up);
                    }
                }
                Either::First(Err(RxError::FifoOverflowed)) => {
                    with_state(|s| {
                        s.uart_overruns = s.uart_overruns.saturating_add(1);
                        s.flags.insert(Flags::UART_OVERRUN);
                    });
                }
                Either::First(Err(e)) => log::warn!("lidar: uart rx: {e:?}"),
                Either::Second(true) => {}
                Either::Second(false) => break,
            }
        }

        if let Err(e) = uart.write_async(stop_request().bytes()).await {
            log::warn!("lidar: cannot send STOP: {e:?}");
        }
        pump.stop();
        let stats = pump.stats();
        log::info!(
            "lidar: stopped after {} nodes ({} resync bytes, {} descriptor skips)",
            stats.nodes,
            stats.resync_bytes,
            stats.descriptor_skips
        );
    }
}

/// The time the rotation took: the gap to the previous frame when it is plausible, else nominal.
fn rotation_period_s(previous_ms: Option<u32>, now_ms: u32) -> f32 {
    match previous_ms.map(|p| now_ms.wrapping_sub(p)) {
        Some(ms @ 50..=250) => f32::from(ms as u16) / 1000.0,
        _ => rover_params::LIDAR_PERIOD_S,
    }
}

/// Move every point into the robot frame at the end of the rotation (docs/derivations/05).
fn deskew(frame: &mut ScanFrame, period_s: f32) {
    let (v_m_s, w_rad_s) = with_state(|s| s.twist);
    let Some(first) = frame.points.first() else { return };
    let motion = Motion {
        v_m_s,
        w_rad_s,
        period_s,
        start_q6: first.angle_q6,
    };
    if !is_worth_it(motion) {
        return;
    }
    for p in &mut frame.points {
        (p.angle_q6, p.dist_q2) = deskew_point(p.angle_q6, p.dist_q2, motion);
    }
    // Keep the order consumers expect: increasing angle.
    frame.points.sort_unstable_by_key(|p| p.angle_q6);
}

fn set_link(state: LinkState) {
    with_state(|s| s.lidar = state);
}

/// Drop the oldest queued rotation rather than block the reader.
fn publish(frame: ScanFrame) {
    if let Err(embassy_sync::channel::TrySendError::Full(frame)) = SCANS.try_send(frame) {
        let _ = SCANS.try_receive();
        let _ = SCANS.try_send(frame);
    }
}
