//! The frames against fixtures/proto.json, the bytes the Python side (and any app) must produce.
#![allow(clippy::unwrap_used, clippy::float_cmp, missing_docs)]

use rover_proto::{FrameError, HEALTH_LEN, HealthFrame, ODOM_LEN, OdomFrame, RawSample, faults, odom_flags};
use serde_json::Value;

fn fixture() -> Value {
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/../../fixtures/proto.json");
    serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap()
}

fn bytes(v: &Value) -> Vec<u8> {
    v.as_array()
        .unwrap()
        .iter()
        .map(|b| b.as_u64().unwrap() as u8)
        .collect()
}

#[test]
fn odometry_frame_bytes_and_json() {
    let fx = fixture();
    let frame: OdomFrame = serde_json::from_value(fx["odom"]["fields"].clone()).unwrap();
    assert_eq!(frame.flags, odom_flags::FUSED | odom_flags::MOVING);
    assert_eq!(frame.encode().to_vec(), bytes(&fx["odom"]["bytes"]));
    assert_eq!(OdomFrame::decode(&bytes(&fx["odom"]["bytes"])), Ok(frame));
    assert_eq!(serde_json::to_value(frame).unwrap(), fx["odom"]["fields"]);
}

#[test]
fn health_frame_bytes_and_json() {
    let fx = fixture();
    let frame: HealthFrame = serde_json::from_value(fx["health"]["fields"].clone()).unwrap();
    assert_eq!(frame.faults, faults::STALL | faults::COMPUTE_BATTERY_LOW);
    assert_eq!(frame.encode().to_vec(), bytes(&fx["health"]["bytes"]));
    assert_eq!(HealthFrame::decode(&bytes(&fx["health"]["bytes"])), Ok(frame));
    assert_eq!(serde_json::to_value(frame).unwrap(), fx["health"]["fields"]);
}

#[test]
fn short_and_unknown_frames_are_refused_and_longer_ones_accepted() {
    let frame = OdomFrame {
        heading_e4rad: -31416,
        x_mm: -5,
        ..OdomFrame::default()
    };
    let mut long = frame.encode().to_vec();
    long.extend([9, 9, 9]);
    assert_eq!(OdomFrame::decode(&long), Ok(frame));
    assert_eq!(
        OdomFrame::decode(&long[..ODOM_LEN - 1]),
        Err(FrameError::TooShort)
    );
    long[0] = 2;
    assert_eq!(OdomFrame::decode(&long), Err(FrameError::Version(2)));
    assert_eq!(
        HealthFrame::decode(&[1; HEALTH_LEN - 1]),
        Err(FrameError::TooShort)
    );
    assert_eq!(HealthFrame::decode(&[7; HEALTH_LEN]), Err(FrameError::Version(7)));
}

#[test]
fn raw_sample_json_is_the_calibration_log_line() {
    let s = RawSample {
        t_ms: 1200,
        counts: [10, 11, -3, -4],
        gyro_yaw_e4rad: 31416,
    };
    assert_eq!(
        serde_json::to_string(&s).unwrap(),
        r#"{"t_ms":1200,"counts":[10,11,-3,-4],"gyro_yaw_e4rad":31416}"#
    );
}
