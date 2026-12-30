// Rust contract for LangGraph's `langgraph.cache.base` owner.

use std::collections::HashMap;

/// A cache namespace, represented as its ordered path components.
pub type Namespace = Vec<String>;

/// A cache key paired with its namespace.
pub type FullKey = (Namespace, String);

/// The typed serialization operations required by a cache implementation.
pub trait SerializerProtocol<ValueT> {
    /// Errors raised while encoding or decoding a cached value.
    type Error;

    /// Encodes a value and returns its serializer tag and payload bytes.
    fn dumps_typed(&self, value: &ValueT) -> Result<(String, Vec<u8>), Self::Error>;

    /// Decodes a value from its serializer tag and payload bytes.
    fn loads_typed(&self, encoding: &str, value: &[u8]) -> Result<ValueT, Self::Error>;
}

/// The sync and async cache contract corresponding to Python's abstract base.
#[allow(async_fn_in_trait)]
pub trait BaseCache<ValueT> {
    /// The error type used by this cache and its serializer.
    type Error;

    /// The serializer selected by the implementation or cache constructor.
    type Serde: SerializerProtocol<ValueT, Error = Self::Error>;

    /// Constructs a cache, using its configured default when `serde` is absent.
    fn new(serde: Option<Self::Serde>) -> Self
    where
        Self: Sized;

    /// Returns the serializer used for cached values.
    fn serde(&self) -> &Self::Serde;

    /// Reads all present values for the requested full keys.
    fn get(&self, keys: &[FullKey]) -> Result<HashMap<FullKey, ValueT>, Self::Error>;

    /// Asynchronously reads all present values for the requested full keys.
    async fn aget(&self, keys: &[FullKey]) -> Result<HashMap<FullKey, ValueT>, Self::Error>;

    /// Writes values and optional TTLs for the supplied full keys.
    fn set(
        &self,
        pairs: &HashMap<FullKey, (ValueT, Option<i64>)>,
    ) -> Result<(), Self::Error>;

    /// Asynchronously writes values and optional TTLs for the supplied keys.
    async fn aset(
        &self,
        pairs: &HashMap<FullKey, (ValueT, Option<i64>)>,
    ) -> Result<(), Self::Error>;

    /// Removes values in the selected namespaces, or every value when absent.
    fn clear(&self, namespaces: Option<&[Namespace]>) -> Result<(), Self::Error>;

    /// Asynchronously removes values in the selected namespaces, or all values.
    async fn aclear(&self, namespaces: Option<&[Namespace]>) -> Result<(), Self::Error>;
}

#[cfg(test)]
mod tests {
    use std::{collections::HashMap, convert::Infallible};

    use crate::cache::base::{BaseCache, FullKey, Namespace, SerializerProtocol};

    #[derive(Default)]
    struct ProbeSerializer;

    impl SerializerProtocol<String> for ProbeSerializer {
        type Error = Infallible;

        fn dumps_typed(&self, value: &String) -> Result<(String, Vec<u8>), Self::Error> {
            Ok(("text".into(), value.as_bytes().to_vec()))
        }

        fn loads_typed(&self, _encoding: &str, value: &[u8]) -> Result<String, Self::Error> {
            Ok(String::from_utf8_lossy(value).into_owned())
        }
    }

    struct ProbeCache(ProbeSerializer);

    impl BaseCache<String> for ProbeCache {
        type Error = Infallible;
        type Serde = ProbeSerializer;

        fn new(serde: Option<Self::Serde>) -> Self {
            Self(serde.unwrap_or_default())
        }

        fn serde(&self) -> &Self::Serde {
            &self.0
        }

        fn get(&self, _keys: &[FullKey]) -> Result<HashMap<FullKey, String>, Self::Error> {
            Ok(HashMap::new())
        }

        async fn aget(&self, keys: &[FullKey]) -> Result<HashMap<FullKey, String>, Self::Error> {
            self.get(keys)
        }

        fn set(
            &self,
            _pairs: &HashMap<FullKey, (String, Option<i64>)>,
        ) -> Result<(), Self::Error> {
            Ok(())
        }

        async fn aset(
            &self,
            pairs: &HashMap<FullKey, (String, Option<i64>)>,
        ) -> Result<(), Self::Error> {
            self.set(pairs)
        }

        fn clear(&self, _namespaces: Option<&[Namespace]>) -> Result<(), Self::Error> {
            Ok(())
        }

        async fn aclear(&self, namespaces: Option<&[Namespace]>) -> Result<(), Self::Error> {
            self.clear(namespaces)
        }
    }

    #[test]
    fn base_cache_contract_is_exported_at_its_upstream_path() {
        let cache = ProbeCache::new(None);
        let namespace: Namespace = vec!["graph".into(), "node".into()];
        let full_key: FullKey = (namespace.clone(), "result".into());

        assert_eq!(full_key.0, namespace);
        assert_eq!(full_key.1, "result");
        assert!(cache
            .get(std::slice::from_ref(&full_key))
            .unwrap()
            .is_empty());
        cache
            .set(&HashMap::from([(full_key.clone(), ("value".into(), Some(30)))]))
            .unwrap();
        cache
            .clear(Some(std::slice::from_ref(&full_key.0)))
            .unwrap();

        drop(cache.aget(std::slice::from_ref(&full_key)));
        drop(cache.aset(&HashMap::from([(full_key.clone(), ("value".into(), None))])));
        drop(cache.aclear(None));
    }
}
