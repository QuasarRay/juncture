use pyo3::{prelude::*, types::PyModule};

fn is_server_error_status(status_code: Bound<'_, PyAny>) -> PyResult<bool> {
    let operator = PyModule::import(status_code.py(), "operator")?;
    if !operator
        .getattr("le")?
        .call1((500, status_code.clone()))?
        .is_truthy()?
    {
        return Ok(false);
    }
    operator
        .getattr("lt")?
        .call1((status_code, 600))?
        .is_truthy()
}

#[pyfunction]
fn default_retry_on(exc: Bound<'_, PyAny>) -> PyResult<bool> {
    let py = exc.py();
    let builtins = PyModule::import(py, "builtins")?;

    if exc.is_instance(&builtins.getattr("ConnectionError")?)? {
        return Ok(true);
    }

    let httpx = PyModule::import(py, "httpx")?;
    if exc.is_instance(&httpx.getattr("HTTPStatusError")?)? {
        return is_server_error_status(exc.getattr("response")?.getattr("status_code")?);
    }

    let requests = PyModule::import(py, "requests")?;
    if exc.is_instance(&requests.getattr("HTTPError")?)? {
        let response = exc.getattr("response")?;
        if response.is_none() {
            return Ok(true);
        }
        return is_server_error_status(response.getattr("status_code")?);
    }

    for name in [
        "ValueError",
        "TypeError",
        "ArithmeticError",
        "ImportError",
        "LookupError",
        "NameError",
        "SyntaxError",
        "RuntimeError",
        "ReferenceError",
        "StopIteration",
        "StopAsyncIteration",
        "OSError",
    ] {
        if exc.is_instance(&builtins.getattr(name)?)? {
            return Ok(false);
        }
    }

    Ok(true)
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(default_retry_on, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyDict, types::PyModule};

    use super::default_retry_on;

    #[test]
    fn default_retry_on_matches_connection_programming_and_http_errors() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let fixture = PyModule::from_code(
                py,
                c"import types\nhttpx = types.ModuleType('httpx')\nrequests = types.ModuleType('requests')\nclass HTTPStatusError(Exception):\n    def __init__(self, status):\n        self.response = types.SimpleNamespace(status_code=status)\nclass HTTPError(Exception):\n    pass\nhttpx.HTTPStatusError = HTTPStatusError\nrequests.HTTPError = HTTPError\nhttp_503 = HTTPStatusError(503)\nhttp_404 = HTTPStatusError(404)\nhttp_600 = HTTPStatusError(600)\nreq_502 = HTTPError('bad gateway')\nreq_502.response = types.SimpleNamespace(status_code=502)\nreq_400 = HTTPError('bad request')\nreq_400.response = types.SimpleNamespace(status_code=400)\nreq_no_response = HTTPError('connection failed')\nreq_no_response.response = None\ncustom_error = type('CustomError', (Exception,), {})()",
                c"_retry_tests.py",
                c"_retry_tests",
            )?;
            let sys = PyModule::import(py, "sys")?;
            let modules = sys.getattr("modules")?.cast_into::<PyDict>()?;
            let old_httpx = modules.get_item("httpx")?;
            let old_requests = modules.get_item("requests")?;
            modules.set_item("httpx", fixture.getattr("httpx")?)?;
            modules.set_item("requests", fixture.getattr("requests")?)?;

            let assertions = (|| -> PyResult<()> {
                let builtins = PyModule::import(py, "builtins")?;
                assert!(default_retry_on(
                    builtins
                        .getattr("ConnectionError")?
                        .call1(("connection refused",))?
                )?);
                for name in [
                    "ValueError",
                    "TypeError",
                    "ArithmeticError",
                    "ImportError",
                    "LookupError",
                    "NameError",
                    "SyntaxError",
                    "RuntimeError",
                    "ReferenceError",
                    "StopIteration",
                    "StopAsyncIteration",
                    "OSError",
                ] {
                    let error = builtins.getattr(name)?.call1(("expected non-retryable",))?;
                    assert!(!default_retry_on(error)?, "{name} should not retry");
                }

                for (name, expected) in [
                    ("http_503", true),
                    ("http_404", false),
                    ("http_600", false),
                    ("req_502", true),
                    ("req_400", false),
                    ("req_no_response", true),
                    ("custom_error", true),
                ] {
                    assert_eq!(
                        default_retry_on(fixture.getattr(name)?)?,
                        expected,
                        "unexpected retry decision for {name}"
                    );
                }
                Ok(())
            })();

            match old_httpx {
                Some(module) => modules.set_item("httpx", module)?,
                None => modules.del_item("httpx")?,
            }
            match old_requests {
                Some(module) => modules.set_item("requests", module)?,
                None => modules.del_item("requests")?,
            }
            assertions
        })
        .expect("default retry decisions should match the pinned owner");
    }
}
