use pyo3::{
    prelude::*,
    types::{PyDict, PyModule, PyTuple},
};

fn freeze<'py>(
    py: Python<'py>,
    value: Bound<'py, PyAny>,
    depth: i64,
    hashable: &Bound<'py, PyAny>,
    mapping: &Bound<'py, PyAny>,
    sequence: &Bound<'py, PyAny>,
) -> PyResult<Bound<'py, PyAny>> {
    if value.is_instance(hashable)? || depth <= 0 {
        return Ok(value);
    }

    if value.is_instance(mapping)? {
        let frozen = value
            .call_method0("items")?
            .try_iter()?
            .map(|pair| -> PyResult<Bound<'py, PyAny>> {
                let pair = pair?.cast_into::<PyTuple>()?;
                let key = pair.get_item(0)?;
                let item = pair.get_item(1)?;
                Ok(PyTuple::new(
                    py,
                    [
                        key,
                        freeze(py, item, depth - 1, hashable, mapping, sequence)?,
                    ],
                )?
                .into_any())
            })
            .collect::<PyResult<Vec<_>>>()?;
        let sorted = PyModule::import(py, "builtins")?
            .getattr("sorted")?
            .call1((PyTuple::new(py, frozen)?,))?;
        let sorted = sorted.try_iter()?.collect::<PyResult<Vec<_>>>()?;
        return Ok(PyTuple::new(py, sorted)?.into_any());
    }

    if value.is_instance(sequence)? {
        let frozen = value
            .try_iter()?
            .map(|item| freeze(py, item?, depth - 1, hashable, mapping, sequence))
            .collect::<PyResult<Vec<_>>>()?;
        return Ok(PyTuple::new(py, frozen)?.into_any());
    }

    if value.hasattr("tobytes")? {
        let class_name = value.get_type().getattr("__name__")?;
        let raw_bytes = value.call_method0("tobytes")?;
        let shape = if value.hasattr("shape")? {
            value.getattr("shape")?
        } else {
            py.None().into_bound(py)
        };
        return Ok(PyTuple::new(py, [class_name, raw_bytes, shape])?.into_any());
    }

    Ok(value)
}

fn freeze_with_default_protocols<'py>(
    py: Python<'py>,
    value: Bound<'py, PyAny>,
    depth: i64,
) -> PyResult<Bound<'py, PyAny>> {
    let collections_abc = PyModule::import(py, "collections.abc")?;
    freeze(
        py,
        value,
        depth,
        &collections_abc.getattr("Hashable")?,
        &collections_abc.getattr("Mapping")?,
        &collections_abc.getattr("Sequence")?,
    )
}

#[pyfunction(name = "_freeze", signature = (obj, depth=10))]
fn cache_freeze<'py>(obj: Bound<'py, PyAny>, depth: i64) -> PyResult<Py<PyAny>> {
    Ok(freeze_with_default_protocols(obj.py(), obj, depth)?.unbind())
}

#[pyfunction(signature = (*args, **kwargs))]
fn default_cache_key<'py>(
    args: &Bound<'py, PyTuple>,
    kwargs: Option<&Bound<'py, PyDict>>,
) -> PyResult<Py<PyAny>> {
    let py = args.py();
    let kwargs = kwargs.cloned().unwrap_or_else(|| PyDict::new(py));
    let frozen_args = freeze_with_default_protocols(py, args.clone().into_any(), 10)?;
    let frozen_kwargs = freeze_with_default_protocols(py, kwargs.into_any(), 10)?;
    let payload = PyTuple::new(py, [frozen_args, frozen_kwargs])?;
    let options = PyDict::new(py);
    options.set_item("protocol", 5)?;
    options.set_item("fix_imports", false)?;
    Ok(PyModule::import(py, "pickle")?
        .getattr("dumps")?
        .call((payload,), Some(&options))?
        .unbind())
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = module.py();
    let cache = PyModule::new(py, "langgraph._internal._cache")?;
    let collections_abc = PyModule::import(py, "collections.abc")?;
    cache.add("Hashable", collections_abc.getattr("Hashable")?)?;
    cache.add("Mapping", collections_abc.getattr("Mapping")?)?;
    cache.add("Sequence", collections_abc.getattr("Sequence")?)?;
    cache.add("Any", PyModule::import(py, "typing")?.getattr("Any")?)?;
    cache.add_function(wrap_pyfunction!(cache_freeze, &cache)?)?;
    cache.add_function(wrap_pyfunction!(default_cache_key, &cache)?)?;
    module.add_submodule(&cache)
}

#[cfg(test)]
mod tests {
    use pyo3::{
        prelude::*,
        types::{PyDict, PyList, PyModule, PyTuple},
    };

    use super::{freeze_with_default_protocols, register};

    #[test]
    fn freeze_preserves_hashable_values_sorts_mappings_and_caps_depth() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let scalar = 17_i64.into_pyobject(py)?.into_any();
            let frozen_scalar = freeze_with_default_protocols(py, scalar.clone(), 10)?;
            assert!(frozen_scalar.is(&scalar));

            let mapping = PyDict::new(py);
            mapping.set_item("z", PyList::new(py, [3_i64])?)?;
            mapping.set_item("a", PyList::new(py, [1_i64, 2_i64])?)?;
            let frozen_mapping = freeze_with_default_protocols(py, mapping.into_any(), 10)?;
            let a = "a".into_pyobject(py)?.into_any();
            let z = "z".into_pyobject(py)?.into_any();
            let a_values = PyTuple::new(py, [1_i64, 2_i64])?.into_any();
            let z_values = PyTuple::new(py, [3_i64])?.into_any();
            let a_pair = PyTuple::new(py, [a, a_values])?;
            let z_pair = PyTuple::new(py, [z, z_values])?;
            let expected = PyTuple::new(py, [a_pair, z_pair])?;
            assert!(frozen_mapping.eq(expected)?);

            let deeply_nested = PyList::new(py, [PyList::new(py, [1_i64])?])?.into_any();
            let untouched = freeze_with_default_protocols(py, deeply_nested.clone(), 0)?;
            assert!(untouched.is(&deeply_nested));
            Ok(())
        })
        .expect("cache arguments should freeze by the pinned recursive rules");
    }

    #[test]
    fn freeze_uses_tobytes_class_name_and_optional_shape() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let values = PyModule::from_code(
                py,
                c"class WithShape:\n    __hash__ = None\n    shape = (2, 3)\n    def tobytes(self):\n        return b'array-data'\nclass WithoutShape:\n    __hash__ = None\n    def tobytes(self):\n        return b'flat-data'\nwith_shape = WithShape()\nwithout_shape = WithoutShape()",
                c"_cache.py",
                c"cache_freeze_tests",
            )?;
            let with_shape = freeze_with_default_protocols(
                py,
                values.getattr("with_shape")?.into_any(),
                10,
            )?;
            let expected_shape = PyTuple::new(py, [2_i64, 3_i64])?;
            let expected_with_shape = PyTuple::new(
                py,
                [
                    "WithShape".into_pyobject(py)?.into_any(),
                    b"array-data".into_pyobject(py)?.into_any(),
                    expected_shape.into_any(),
                ],
            )?;
            assert!(with_shape.eq(expected_with_shape)?);

            let without_shape = freeze_with_default_protocols(
                py,
                values.getattr("without_shape")?.into_any(),
                10,
            )?;
            let expected_without_shape = PyTuple::new(
                py,
                [
                    "WithoutShape".into_pyobject(py)?.into_any(),
                    b"flat-data".into_pyobject(py)?.into_any(),
                    py.None().into_bound(py),
                ],
            )?;
            assert!(without_shape.eq(expected_without_shape)?);
            Ok(())
        })
        .expect("tobytes objects should freeze with type names and optional shape");
    }

    #[test]
    fn default_cache_key_uses_sorted_freezing_and_pickle_protocol_five() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let parent = PyModule::new(py, "_langgraph_native")?;
            register(&parent)?;
            let cache = parent.getattr("_cache")?;
            assert_eq!(
                cache.getattr("__name__")?.extract::<String>()?,
                "langgraph._internal._cache"
            );

            let first = PyDict::new(py);
            first.set_item("a", PyList::new(py, [1_i64, 2_i64])?)?;
            first.set_item("b", PyList::new(py, [3_i64])?)?;
            let second = PyDict::new(py);
            second.set_item("b", PyList::new(py, [3_i64])?)?;
            second.set_item("a", PyList::new(py, [1_i64, 2_i64])?)?;
            let args = PyTuple::empty(py);
            let function = cache.getattr("default_cache_key")?;
            let key = function.call(args.clone(), Some(&first))?;
            let reordered_key = function.call(args.clone(), Some(&second))?;
            assert!(key.eq(reordered_key)?);

            let python = PyModule::import(py, "pickle")?;
            let options = PyDict::new(py);
            options.set_item("protocol", 5)?;
            options.set_item("fix_imports", false)?;
            let frozen_args = freeze_with_default_protocols(py, args.into_any(), 10)?;
            let frozen_kwargs = freeze_with_default_protocols(py, first.into_any(), 10)?;
            let expected = python.getattr("dumps")?.call(
                (PyTuple::new(py, [frozen_args, frozen_kwargs])?,),
                Some(&options),
            )?;
            assert!(key.eq(expected)?);
            Ok(())
        })
        .expect("cache keys should use deterministic protocol-five pickle payloads");
    }
}
