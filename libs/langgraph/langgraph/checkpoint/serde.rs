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

fn encode_msgpack_ext(code: i8, payload: &[u8]) -> Vec<u8> {
    let length = payload.len();
    let mut encoded = Vec::with_capacity(length + 6);
    match length {
        1 => encoded.extend_from_slice(&[0xd4, code as u8]),
        2 => encoded.extend_from_slice(&[0xd5, code as u8]),
        4 => encoded.extend_from_slice(&[0xd6, code as u8]),
        8 => encoded.extend_from_slice(&[0xd7, code as u8]),
        16 => encoded.extend_from_slice(&[0xd8, code as u8]),
        length if length <= u8::MAX as usize => {
            encoded.extend_from_slice(&[0xc7, length as u8, code as u8]);
        }
        length if length <= u16::MAX as usize => {
            encoded.push(0xc8);
            encoded.extend_from_slice(&(length as u16).to_be_bytes());
            encoded.push(code as u8);
        }
        _ => {
            encoded.push(0xc9);
            encoded.extend_from_slice(&(length as u32).to_be_bytes());
            encoded.push(code as u8);
        }
    }
    encoded.extend_from_slice(payload);
    encoded
}

fn encode_msgpack_string_array(fields: &[&str]) -> Vec<u8> {
    let mut payload = Vec::new();
    if fields.len() <= 15 {
        payload.push(0x90 | fields.len() as u8);
    } else if fields.len() <= u16::MAX as usize {
        payload.push(0xdc);
        payload.extend_from_slice(&(fields.len() as u16).to_be_bytes());
    } else {
        payload.push(0xdd);
        payload.extend_from_slice(&(fields.len() as u32).to_be_bytes());
    }
    for field in fields {
        payload.extend_from_slice(&encode_msgpack_string(field));
    }
    payload
}

fn encode_msgpack_uuid(module: &str, class_name: &str, value: &str) -> Vec<u8> {
    let payload = encode_msgpack_string_array(&[module, class_name, value]);
    encode_msgpack_ext(0, &payload)
}

fn encode_msgpack_datetime(module: &str, class_name: &str, value: &str, method: &str) -> Vec<u8> {
    let payload = encode_msgpack_string_array(&[module, class_name, value, method]);
    encode_msgpack_ext(3, &payload)
}

fn msgpack_allowlist_contains(module: &str, name: &str, allowed: &[(String, String)]) -> bool {
    allowed
        .iter()
        .any(|(allowed_module, allowed_name)| allowed_module == module && allowed_name == name)
}

fn msgpack_union_args<'py>(typ: Bound<'py, PyAny>) -> PyResult<Bound<'py, PyAny>> {
    typ.getattr("__args__")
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

/// Encodes one UUID using LangGraph's constructor single-argument extension.
#[pyfunction]
fn checkpoint_serde_dump_uuid<'py>(
    py: Python<'py>,
    module: &str,
    class_name: &str,
    value: &str,
) -> (String, Bound<'py, PyBytes>) {
    let encoded = encode_msgpack_uuid(module, class_name, value);
    ("msgpack".to_owned(), PyBytes::new(py, &encoded))
}

/// Encodes one datetime using LangGraph's method-single-argument extension.
#[pyfunction]
fn checkpoint_serde_dump_datetime<'py>(
    py: Python<'py>,
    module: &str,
    class_name: &str,
    value: &str,
    method: &str,
) -> (String, Bound<'py, PyBytes>) {
    let encoded = encode_msgpack_datetime(module, class_name, value, method);
    ("msgpack".to_owned(), PyBytes::new(py, &encoded))
}

/// Checks one exact module and class pair against explicit MsgPack entries.
#[pyfunction]
fn checkpoint_serde_allowlist_contains(
    module: &str,
    class_name: &str,
    allowed: Vec<(String, String)>,
) -> bool {
    msgpack_allowlist_contains(module, class_name, &allowed)
}

/// Returns the arguments of a typing or PEP 604 union.
#[pyfunction]
fn checkpoint_serde_union_args<'py>(typ: Bound<'py, PyAny>) -> PyResult<Bound<'py, PyAny>> {
    msgpack_union_args(typ)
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
    module.add_function(wrap_pyfunction!(checkpoint_serde_dump_uuid, module)?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_dump_datetime, module)?)?;
    module.add_function(wrap_pyfunction!(
        checkpoint_serde_allowlist_contains,
        module
    )?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_union_args, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::{
        decode_msgpack_string, encode_msgpack_datetime, encode_msgpack_string,
        encode_msgpack_string_array, encode_msgpack_uuid, msgpack_allowlist_contains,
    };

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

    #[test]
    fn uuid_uses_the_upstream_single_argument_extension_layout() {
        let value = "00000000000000000000000000000001";
        let encoded = encode_msgpack_uuid("uuid", "UUID", value);
        let mut expected = vec![0xc7, 45, 0, 0x93];
        expected.extend_from_slice(&[0xa4, b'u', b'u', b'i', b'd']);
        expected.extend_from_slice(&[0xa4, b'U', b'U', b'I', b'D']);
        expected.extend_from_slice(&[0xd9, 32]);
        expected.extend_from_slice(value.as_bytes());
        assert_eq!(encoded, expected);
    }

    #[test]
    fn datetime_uses_the_upstream_method_extension_layout() {
        let value = "2024-04-19T23:04:57.051022+23:59";
        let encoded = encode_msgpack_datetime("datetime", "datetime", value, "fromisoformat");
        assert_eq!(&encoded[..3], &[0xc7, encoded[1], 3]);
        assert_eq!(encoded.len(), encoded[1] as usize + 3);
        assert_eq!(
            &encoded[3..],
            encode_msgpack_string_array(&["datetime", "datetime", value, "fromisoformat"])
        );
    }

    #[test]
    fn msgpack_allowlist_matches_only_exact_module_and_class_pairs() {
        let allowed = vec![
            ("tests.test_jsonplus".to_owned(), "MyPydantic".to_owned()),
            ("tests.test_jsonplus".to_owned(), "InnerPydantic".to_owned()),
        ];
        assert!(msgpack_allowlist_contains(
            "tests.test_jsonplus",
            "MyPydantic",
            &allowed
        ));
        assert!(!msgpack_allowlist_contains(
            "tests.test_jsonplus",
            "AnotherPydantic",
            &allowed
        ));
        assert!(!msgpack_allowlist_contains(
            "other.module",
            "MyPydantic",
            &allowed
        ));
    }
}
