use pyo3::{
    prelude::*,
    types::{PyByteArray, PyBytes},
};

fn encode_msgpack_string(value: &str) -> Vec<u8> {
    let bytes = value.as_bytes();
    let length = bytes.len();
    let mut encoded = Vec::with_capacity(length + 5);
    if length <= 31 {
        encoded.push(0xa0 | length as u8);
    } else if length <= u8::MAX as usize {
        encoded.extend_from_slice(&[0xd9, length as u8]);
    } else if length <= u16::MAX as usize {
        encoded.push(0xda);
        encoded.extend_from_slice(&(length as u16).to_be_bytes());
    } else {
        encoded.push(0xdb);
        encoded.extend_from_slice(&(length as u32).to_be_bytes());
    }
    encoded.extend_from_slice(bytes);
    encoded
}

fn decode_msgpack_string(encoded: &[u8]) -> Option<String> {
    let (&tag, mut rest) = encoded.split_first()?;
    let length = match tag {
        0xa0..=0xbf => (tag & 0x1f) as usize,
        0xd9 => {
            let (&length, next) = rest.split_first()?;
            rest = next;
            length as usize
        }
        0xda => {
            let (length, next) = rest.split_at_checked(2)?;
            rest = next;
            u16::from_be_bytes(length.try_into().ok()?) as usize
        }
        0xdb => {
            let (length, next) = rest.split_at_checked(4)?;
            rest = next;
            u32::from_be_bytes(length.try_into().ok()?) as usize
        }
        _ => return None,
    };
    if rest.len() != length {
        return None;
    }
    String::from_utf8(rest.to_vec()).ok()
}

/// Encodes the standalone None value using LangGraph's typed tag.
#[pyfunction]
fn checkpoint_serde_dump_null<'py>(py: Python<'py>) -> (String, Bound<'py, PyBytes>) {
    ("null".to_owned(), PyBytes::new(py, &[]))
}

/// Encodes standalone bytes without changing their type or payload.
#[pyfunction]
fn checkpoint_serde_dump_bytes<'py>(value: Bound<'py, PyBytes>) -> (String, Bound<'py, PyBytes>) {
    ("bytes".to_owned(), value)
}

/// Encodes standalone bytearray without changing its type or payload.
#[pyfunction]
fn checkpoint_serde_dump_bytearray<'py>(
    value: Bound<'py, PyByteArray>,
) -> (String, Bound<'py, PyByteArray>) {
    ("bytearray".to_owned(), value)
}

/// Encodes one standalone string using the standard MessagePack string markers.
#[pyfunction]
fn checkpoint_serde_dump_msgpack_string<'py>(
    py: Python<'py>,
    value: &str,
) -> (String, Bound<'py, PyBytes>) {
    let encoded = encode_msgpack_string(value);
    ("msgpack".to_owned(), PyBytes::new(py, &encoded))
}

/// Decodes the standalone None tag. The upstream format ignores its payload.
#[pyfunction]
fn checkpoint_serde_load_null(py: Python<'_>, _data: Bound<'_, PyAny>) -> Py<PyAny> {
    py.None()
}

/// Decodes the standalone bytes tag without changing its type or payload.
#[pyfunction]
fn checkpoint_serde_load_bytes<'py>(data: Bound<'py, PyBytes>) -> Bound<'py, PyBytes> {
    data
}

/// Decodes the standalone bytearray tag into a fresh Python bytearray.
#[pyfunction]
fn checkpoint_serde_load_bytearray<'py>(
    py: Python<'py>,
    data: Bound<'py, PyAny>,
) -> PyResult<Bound<'py, PyByteArray>> {
    let bytes = data.extract::<Vec<u8>>()?;
    Ok(PyByteArray::new(py, &bytes))
}

/// Decodes a standalone MessagePack string, leaving other tags to the Python codec.
#[pyfunction]
fn checkpoint_serde_load_msgpack_string(data: Bound<'_, PyBytes>) -> Option<String> {
    decode_msgpack_string(data.as_bytes())
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(checkpoint_serde_dump_null, module)?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_load_null, module)?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_dump_bytes, module)?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_load_bytes, module)?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_dump_bytearray, module)?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_load_bytearray, module)?)?;
    module.add_function(wrap_pyfunction!(
        checkpoint_serde_dump_msgpack_string,
        module
    )?)?;
    module.add_function(wrap_pyfunction!(
        checkpoint_serde_load_msgpack_string,
        module
    )?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::{decode_msgpack_string, encode_msgpack_string};

    #[test]
    fn msgpack_strings_round_trip_at_marker_boundaries() {
        for length in [0, 31, 32, 255, 256, 65_535, 65_536] {
            let value = "x".repeat(length);
            let encoded = encode_msgpack_string(&value);
            assert_eq!(
                decode_msgpack_string(&encoded).as_deref(),
                Some(value.as_str())
            );
        }

        assert_eq!(encode_msgpack_string(""), [0xa0]);
        assert_eq!(encode_msgpack_string("a"), [0xa1, b'a']);
        assert_eq!(encode_msgpack_string("é"), [0xa2, 0xc3, 0xa9]);
    }

    #[test]
    fn msgpack_string_decoder_rejects_non_strings_and_malformed_payloads() {
        for encoded in [
            &[][..],
            &[0xc0][..],
            &[0xd9][..],
            &[0xd9, 2, b'x'][..],
            &[0xa1, 0xff][..],
        ] {
            assert_eq!(decode_msgpack_string(encoded), None);
        }
    }
}
