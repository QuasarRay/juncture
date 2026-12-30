use pyo3::prelude::*;

/// Encodes the timestamp, clock sequence, and node fields of a UUIDv6.
///
/// The Python owner supplies the timestamp and applies the masks required by
/// its public `uuid6` contract. The version and RFC variant bits are applied by
/// the existing Python UUID subclass constructor.
#[pyfunction]
fn uuid6_int(timestamp: u64, clock_seq: u64, node: u64) -> u128 {
    let time_high_and_mid = u128::from((timestamp >> 12) & 0x0000_FFFF_FFFF_FFFF);
    let time_low = u128::from(timestamp & 0x0FFF);
    let sequence = u128::from(clock_seq & 0x3FFF);
    let node = u128::from(node & 0x0000_FFFF_FFFF_FFFF);

    (time_high_and_mid << 80) | (time_low << 64) | (sequence << 48) | node
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(uuid6_int, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::uuid6_int;

    #[test]
    fn uuid6_int_preserves_each_masked_field() {
        let timestamp = 0x1234_5678_9ABC_DEF0;
        let clock_seq = 0x7FFF;
        let node = 0xABCD_EF12_3456;
        let value = uuid6_int(timestamp, clock_seq, node);

        assert_eq!(
            (value >> 80) & 0x0000_FFFF_FFFF_FFFF,
            u128::from((timestamp >> 12) & 0x0000_FFFF_FFFF_FFFF)
        );
        assert_eq!((value >> 64) & 0x0FFF, u128::from(timestamp & 0x0FFF));
        assert_eq!((value >> 48) & 0x3FFF, 0x3FFF);
        assert_eq!(value & 0x0000_FFFF_FFFF_FFFF, u128::from(node));
    }

    #[test]
    fn uuid6_int_truncates_oversized_node_fields() {
        let value = uuid6_int(0, 0, 0x0001_0000_0000_0001);

        assert_eq!(value & 0x0000_FFFF_FFFF_FFFF, 1);
    }
}
