use pyo3::{exceptions::PyValueError, prelude::*, types::PyTuple};

fn make_key(prefix: &str, namespace: &[String], key: &str) -> String {
    let namespace = namespace.join(":");
    if namespace.is_empty() {
        format!("{prefix}{key}")
    } else {
        format!("{prefix}{namespace}:{key}")
    }
}

fn parse_key(prefix: &str, redis_key: &str) -> Result<(Vec<String>, String), String> {
    let Some(remaining) = redis_key.strip_prefix(prefix) else {
        return Err(format!(
            "Key {redis_key} does not start with prefix {prefix}"
        ));
    };

    if let Some((namespace, key)) = remaining.rsplit_once(':') {
        Ok((
            namespace.split(':').map(str::to_owned).collect(),
            key.to_owned(),
        ))
    } else {
        Ok((Vec::new(), remaining.to_owned()))
    }
}

/// Builds the same prefixed Redis key as LangGraph's Python cache.
#[pyfunction]
fn cache_redis_make_key(prefix: &str, namespace: Vec<String>, key: &str) -> String {
    make_key(prefix, &namespace, key)
}

/// Parses the same prefixed Redis key format as LangGraph's Python cache.
#[pyfunction]
fn cache_redis_parse_key<'py>(
    py: Python<'py>,
    prefix: &str,
    redis_key: &str,
) -> PyResult<(Bound<'py, PyTuple>, String)> {
    let (namespace, key) = parse_key(prefix, redis_key).map_err(PyValueError::new_err)?;
    Ok((PyTuple::new(py, namespace)?, key))
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(cache_redis_make_key, module)?)?;
    module.add_function(wrap_pyfunction!(cache_redis_parse_key, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::{make_key, parse_key};

    #[test]
    fn make_key_preserves_upstream_prefix_and_namespace_format() {
        assert_eq!(
            make_key(
                "test:cache:",
                &["graph".to_owned(), "node".to_owned()],
                "key"
            ),
            "test:cache:graph:node:key"
        );
        assert_eq!(make_key("test:cache:", &[], "key"), "test:cache:key");
        assert_eq!(make_key("", &["".to_owned()], "key"), "key");
    }

    #[test]
    fn parse_key_matches_upstream_colon_and_empty_namespace_behavior() {
        assert_eq!(
            parse_key("test:cache:", "test:cache:graph:node:key"),
            Ok((
                vec!["graph".to_owned(), "node".to_owned()],
                "key".to_owned()
            ))
        );
        assert_eq!(
            parse_key("test:cache:", "test:cache:empty_ns"),
            Ok((Vec::new(), "empty_ns".to_owned()))
        );
        assert_eq!(
            parse_key("test:cache:", "test:cache:graph:with:colons:node:key"),
            Ok((
                vec![
                    "graph".to_owned(),
                    "with".to_owned(),
                    "colons".to_owned(),
                    "node".to_owned()
                ],
                "key".to_owned()
            ))
        );
    }

    #[test]
    fn parse_key_keeps_the_upstream_prefix_error() {
        assert_eq!(
            parse_key("expected:", "other:key"),
            Err("Key other:key does not start with prefix expected:".to_owned())
        );
    }
}
