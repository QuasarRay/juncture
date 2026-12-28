use pyo3::{
    exceptions::{PyIndexError, PyValueError},
    prelude::*,
    types::{PyList, PyModule, PyType},
};

fn with_lock<'py>(
    instance: &Bound<'py, PyAny>,
    operation: impl FnOnce() -> PyResult<Bound<'py, PyAny>>,
) -> PyResult<Bound<'py, PyAny>> {
    let lock = instance.getattr("_lock")?;
    lock.call_method0("acquire")?;
    let result = operation();
    let released = lock.call_method0("release");
    let result = result?;
    released?;
    Ok(result)
}

#[pyfunction]
fn native_sync_queue_init(py: Python<'_>, instance: Bound<'_, PyAny>) -> PyResult<()> {
    let deque = PyModule::import(py, "collections")?
        .getattr("deque")?
        .call0()?;
    let threading = PyModule::import(py, "threading")?;
    let count = threading.getattr("Semaphore")?.call1((0,))?;
    let lock = threading.getattr("Lock")?.call0()?;
    instance.setattr("_queue", deque)?;
    instance.setattr("_count", count)?;
    instance.setattr("_lock", lock)?;
    instance.setattr("_waiters", PyList::empty(py))?;
    Ok(())
}

#[pyfunction]
fn native_sync_queue_put<'py>(
    py: Python<'py>,
    instance: Bound<'py, PyAny>,
    item: Bound<'py, PyAny>,
) -> PyResult<()> {
    instance
        .getattr("_queue")?
        .call_method1("append", (item,))?;
    instance.getattr("_count")?.call_method0("release")?;
    let waiters = with_lock(&instance, || {
        let waiters = instance.getattr("_waiters")?;
        instance.setattr("_waiters", PyList::empty(py))?;
        Ok(waiters)
    })?;
    for waiter in waiters.try_iter()? {
        let waiter = waiter?;
        if !waiter.getattr("done")?.call0()?.is_truthy()? {
            waiter.call_method1("set_result", (py.None(),))?;
        }
    }
    Ok(())
}

#[pyfunction]
fn native_sync_queue_get<'py>(
    py: Python<'py>,
    instance: Bound<'py, PyAny>,
    block: Bound<'py, PyAny>,
    timeout: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let is_negative = if timeout.is_none() {
        false
    } else {
        PyModule::import(py, "operator")?
            .getattr("lt")?
            .call1((timeout.clone(), 0))?
            .is_truthy()?
    };
    if is_negative {
        return Err(PyValueError::new_err(
            "'timeout' must be a non-negative number",
        ));
    }
    let acquired = instance
        .getattr("_count")?
        .call_method1("acquire", (block, timeout))?
        .is_truthy()?;
    if !acquired {
        return Err(empty_error(py)?);
    }
    match instance.getattr("_queue")?.call_method0("popleft") {
        Ok(item) => Ok(item.unbind()),
        Err(error) if error.is_instance_of::<PyIndexError>(py) => Err(empty_error(py)?),
        Err(error) => Err(error),
    }
}

fn empty_error(py: Python<'_>) -> PyResult<PyErr> {
    let empty = PyModule::import(py, "queue")?
        .getattr("Empty")?
        .cast_into::<PyType>()?;
    Ok(PyErr::from_type(empty, ()))
}

#[pyfunction]
fn native_sync_queue_waiter<'py>(
    py: Python<'py>,
    instance: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let future = PyModule::import(py, "concurrent.futures")?
        .getattr("Future")?
        .call0()?;
    let result = with_lock(&instance, || {
        if instance.getattr("_queue")?.is_truthy()? {
            future.call_method1("set_result", (py.None(),))?;
        } else {
            instance
                .getattr("_waiters")?
                .call_method1("append", (future.clone(),))?;
        }
        Ok(future.clone())
    })?;
    Ok(result.unbind())
}

#[pyfunction]
fn native_sync_queue_empty(instance: Bound<'_, PyAny>) -> PyResult<bool> {
    Ok(instance.getattr("_queue")?.len()? == 0)
}

#[pyfunction]
fn native_sync_queue_qsize(instance: Bound<'_, PyAny>) -> PyResult<usize> {
    instance.getattr("_queue")?.len()
}

pub(crate) fn register(parent: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = parent.py();
    let queue = PyModule::new(py, "langgraph._internal._queue")?;
    let code = std::ffi::CString::new(
        r#"from __future__ import annotations

import asyncio
import concurrent.futures
import types

class AsyncQueue(asyncio.Queue):
    """Async unbounded FIFO queue with a wait() method.

    Subclassed from asyncio.Queue, adding a wait() method."""

    async def wait(self) -> None:
        """If queue is empty, wait until an item is available.

        Copied from Queue.get(), removing the call to .get_nowait(),
        ie. this doesn't consume the item, just waits for it.
        """
        while self.empty():
            getter = self._get_loop().create_future()
            self._getters.append(getter)
            try:
                await getter
            except BaseException:
                getter.cancel()
                try:
                    self._getters.remove(getter)
                except ValueError:
                    pass
                if not self.empty() and not getter.cancelled():
                    self._wakeup_next(self._getters)
                raise

class SyncQueue:
    """Unbounded FIFO queue with a waiter() method.
    Adapted from pure Python implementation of queue.SimpleQueue.
    """

    def __init__(self):
        _native_sync_queue_init(self)

    def put(self, item, block=True, timeout=None):
        """Put the item on the queue.

        The optional 'block' and 'timeout' arguments are ignored, as this method
        never blocks.  They are provided for compatibility with the Queue class.
        """
        _native_sync_queue_put(self, item)

    def get(self, block=False, timeout=None):
        """Remove and return an item from the queue.

        If optional args 'block' is true and 'timeout' is None (the default),
        block if necessary until an item is available. If 'timeout' is
        a non-negative number, it blocks at most 'timeout' seconds and raises
        the Empty exception if no item was available within that time.
        Otherwise ('block' is false), return an item if one is immediately
        available, else raise the Empty exception ('timeout' is ignored
        in that case).
        """
        return _native_sync_queue_get(self, block, timeout)

    def waiter(self) -> concurrent.futures.Future[None]:
        """Return a future that resolves once an item maybe is available,
        without consuming it or occupying a thread while waiting.
        """
        return _native_sync_queue_waiter(self)

    def empty(self):
        """Return True if the queue is empty, False otherwise (not reliable!)."""
        return _native_sync_queue_empty(self)

    def qsize(self):
        """Return the approximate size of the queue (not reliable!)."""
        return _native_sync_queue_qsize(self)

    __class_getitem__ = classmethod(types.GenericAlias)
"#,
    )?;
    let classes = PyModule::from_code(
        py,
        code.as_c_str(),
        c"_queue.py",
        c"langgraph_queue_methods",
    )?;
    classes.add_function(wrap_pyfunction!(native_sync_queue_init, &classes)?)?;
    classes.add_function(wrap_pyfunction!(native_sync_queue_put, &classes)?)?;
    classes.add_function(wrap_pyfunction!(native_sync_queue_get, &classes)?)?;
    classes.add_function(wrap_pyfunction!(native_sync_queue_waiter, &classes)?)?;
    classes.add_function(wrap_pyfunction!(native_sync_queue_empty, &classes)?)?;
    classes.add_function(wrap_pyfunction!(native_sync_queue_qsize, &classes)?)?;
    let globals = classes
        .getattr("SyncQueue")?
        .getattr("__init__")?
        .getattr("__globals__")?
        .cast_into::<pyo3::types::PyDict>()?;
    for (global_name, function_name) in [
        ("_native_sync_queue_init", "native_sync_queue_init"),
        ("_native_sync_queue_put", "native_sync_queue_put"),
        ("_native_sync_queue_get", "native_sync_queue_get"),
        ("_native_sync_queue_waiter", "native_sync_queue_waiter"),
        ("_native_sync_queue_empty", "native_sync_queue_empty"),
        ("_native_sync_queue_qsize", "native_sync_queue_qsize"),
    ] {
        globals.set_item(global_name, classes.getattr(function_name)?)?;
    }
    for name in ["AsyncQueue", "SyncQueue"] {
        let class = classes.getattr(name)?;
        class.setattr("__module__", "langgraph._internal._queue")?;
        let methods: &[&str] = if name == "SyncQueue" {
            &["__init__", "put", "get", "waiter", "empty", "qsize"]
        } else {
            &["wait"]
        };
        let attributes = class.getattr("__dict__")?;
        for method in methods {
            attributes
                .get_item(*method)?
                .setattr("__module__", "langgraph._internal._queue")?;
        }
        queue.add(name, class)?;
    }
    parent.add_submodule(&queue)
}

#[cfg(test)]
mod tests {
    use pyo3::{exceptions::PyTypeError, prelude::*, types::PyModule};

    use super::register;

    #[test]
    fn sync_queue_preserves_fifo_waiters_errors_and_generic_alias() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let queue = extension.getattr("_queue")?;
            let sync_queue = queue.getattr("SyncQueue")?;
            let instance = sync_queue.call0()?;
            assert!(instance.getattr("empty")?.call0()?.is_truthy()?);
            assert_eq!(instance.getattr("qsize")?.call0()?.extract::<usize>()?, 0);

            let waiting = instance.getattr("waiter")?.call0()?;
            assert!(!waiting.getattr("done")?.call0()?.is_truthy()?);
            instance.getattr("put")?.call1(("first", false, -10))?;
            assert!(waiting.getattr("done")?.call0()?.is_truthy()?);
            assert!(waiting.getattr("result")?.call0()?.is_none());
            instance.getattr("put")?.call1(("second",))?;
            assert_eq!(instance.getattr("qsize")?.call0()?.extract::<usize>()?, 2);
            assert_eq!(
                instance
                    .getattr("get")?
                    .call1((false,))?
                    .extract::<String>()?,
                "first"
            );
            assert_eq!(
                instance
                    .getattr("get")?
                    .call1((false,))?
                    .extract::<String>()?,
                "second"
            );
            assert!(instance.getattr("empty")?.call0()?.is_truthy()?);

            let error = instance
                .getattr("get")?
                .call1((false,))
                .expect_err("empty non-blocking gets raise queue.Empty");
            assert!(error.is_instance_of::<pyo3::exceptions::PyException>(py));
            assert_eq!(
                error
                    .value(py)
                    .get_type()
                    .getattr("__module__")?
                    .extract::<String>()?,
                "_queue"
            );
            let timeout = instance.getattr("get")?.call1((false, -1)).unwrap_err();
            assert_eq!(
                timeout.value(py).str()?.to_string_lossy(),
                "'timeout' must be a non-negative number"
            );
            let invalid_timeout = instance
                .getattr("get")?
                .call1((false, "invalid"))
                .unwrap_err();
            assert!(invalid_timeout.is_instance_of::<PyTypeError>(py));

            let immediate = instance.getattr("waiter")?.call0()?;
            assert!(!immediate.getattr("done")?.call0()?.is_truthy()?);
            instance.getattr("put")?.call1(("wake",))?;
            assert!(immediate.getattr("done")?.call0()?.is_truthy()?);
            let generic_alias =
                sync_queue.get_item(PyModule::import(py, "builtins")?.getattr("str")?)?;
            assert!(
                generic_alias
                    .is_instance(&PyModule::import(py, "types")?.getattr("GenericAlias")?)?
            );
            assert!(generic_alias.getattr("__origin__")?.is(&sync_queue));
            Ok(())
        })
        .expect("SyncQueue should keep its unbounded FIFO and waiter contract");
    }

    #[test]
    fn async_queue_wait_wakes_without_consuming_and_cleans_cancelled_waiters() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let queue = extension.getattr("_queue")?;
            let fixtures = PyModule::from_code(
                py,
                c"import asyncio\nasync def exercise(queue):\n    waiting = asyncio.create_task(queue.wait())\n    await asyncio.sleep(0)\n    queue.put_nowait('ready')\n    await waiting\n    size = queue.qsize()\n    value = queue.get_nowait()\n    cancelled = asyncio.create_task(queue.wait())\n    await asyncio.sleep(0)\n    cancelled.cancel()\n    try:\n        await cancelled\n    except asyncio.CancelledError:\n        pass\n    return size, value, len(queue._getters)\ndef run(coro):\n    return asyncio.run(coro)\n",
                c"async_queue_fixtures.py",
                c"async_queue_fixtures",
            )?;
            let async_queue = queue.getattr("AsyncQueue")?.call0()?;
            let result = fixtures
                .getattr("run")?
                .call1((fixtures.getattr("exercise")?.call1((async_queue,))?,))?;
            assert_eq!(result.get_item(0)?.extract::<usize>()?, 1);
            assert_eq!(result.get_item(1)?.extract::<String>()?, "ready");
            assert_eq!(result.get_item(2)?.extract::<usize>()?, 0);
            Ok(())
        })
        .expect("AsyncQueue wait should wake on data and remove cancelled getters");
    }
}
