// Rust cache contract corresponding to LangGraph's `langgraph.cache.memory`.

use std::{
    collections::HashMap,
    error::Error,
    io::{Error as IoError, ErrorKind},
    marker::PhantomData,
    sync::{Mutex, PoisonError},
    time::{SystemTime, UNIX_EPOCH},
};

use crate::cache::base::{BaseCache, FullKey, Namespace, SerializerProtocol};

struct CacheEntry {
    encoding: String,
    value: Vec<u8>,
    expires_at: Option<f64>,
}

/// An in-memory cache using the serializer supplied at construction.
///
/// Entries are grouped by namespace and store the serializer's tagged bytes,
/// matching the Python owner's `dict[Namespace, dict[str, (str, bytes, ttl)]]`
/// representation. The default serializer is selected through `S::default()`.
pub struct InMemoryCache<ValueT, S> {
    serde: S,
    cache: Mutex<HashMap<Namespace, HashMap<String, CacheEntry>>>,
    value_type: PhantomData<fn() -> ValueT>,
}

impl<ValueT, S> BaseCache<ValueT> for InMemoryCache<ValueT, S>
where
    S: SerializerProtocol<ValueT> + Default,
    S::Error: Error + Send + Sync + 'static,
{
    type Error = Box<dyn Error + Send + Sync>;
    type Serde = S;

    fn new(serde: Option<Self::Serde>) -> Self {
        Self {
            serde: serde.unwrap_or_default(),
            cache: Mutex::new(HashMap::new()),
            value_type: PhantomData,
        }
    }

    fn serde(&self) -> &Self::Serde {
        &self.serde
    }

    fn get(&self, keys: &[FullKey]) -> Result<HashMap<FullKey, ValueT>, Self::Error> {
        if keys.is_empty() {
            return Ok(HashMap::new());
        }

        let now = utc_timestamp_seconds();
        let mut cache = self.cache.lock().unwrap_or_else(PoisonError::into_inner);
        let mut values = HashMap::new();

        for (namespace, key) in keys {
            let entry = cache
                .get(namespace)
                .and_then(|entries| entries.get(key));
            match entry {
                Some(entry) if entry.expires_at.is_none_or(|expires_at| now < expires_at) => {
                    let value = self
                        .serde
                        .loads_typed(&entry.encoding, &entry.value)
                        .map_err(box_error)?;
                    values.insert((namespace.clone(), key.clone()), value);
                }
                Some(_) => {
                    if let Some(entries) = cache.get_mut(namespace) {
                        entries.remove(key);
                    }
                }
                None => {}
            }
        }

        Ok(values)
    }

    async fn aget(&self, keys: &[FullKey]) -> Result<HashMap<FullKey, ValueT>, Self::Error> {
        self.get(keys)
    }

    fn set(&self, pairs: &HashMap<FullKey, (ValueT, Option<i64>)>) -> Result<(), Self::Error> {
        let now = utc_timestamp_seconds();
        let mut cache = self.cache.lock().unwrap_or_else(PoisonError::into_inner);

        for ((namespace, key), (value, ttl)) in pairs {
            let expires_at = ttl.map(|seconds| ttl_expiry(now, seconds)).transpose()?;
            let (encoding, value) = self.serde.dumps_typed(value).map_err(box_error)?;
            cache
                .entry(namespace.clone())
                .or_default()
                .insert(
                    key.clone(),
                    CacheEntry {
                        encoding,
                        value,
                        expires_at,
                    },
                );
        }

        Ok(())
    }

    async fn aset(&self, pairs: &HashMap<FullKey, (ValueT, Option<i64>)>) -> Result<(), Self::Error> {
        self.set(pairs)
    }

    fn clear(&self, namespaces: Option<&[Namespace]>) -> Result<(), Self::Error> {
        let mut cache = self.cache.lock().unwrap_or_else(PoisonError::into_inner);
        match namespaces {
            None => cache.clear(),
            Some(namespaces) => {
                for namespace in namespaces {
                    cache.remove(namespace);
                }
            }
        }
        Ok(())
    }

    async fn aclear(&self, namespaces: Option<&[Namespace]>) -> Result<(), Self::Error> {
        self.clear(namespaces)
    }
}

fn utc_timestamp_seconds() -> f64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_secs_f64()
}

fn ttl_expiry(now: f64, seconds: i64) -> Result<f64, Box<dyn Error + Send + Sync>> {
    const MIN_TIMEDELTA_SECONDS: i64 = -86_399_999_913_600;
    const MAX_TIMEDELTA_SECONDS: i64 = 86_399_999_999_999;

    if !(MIN_TIMEDELTA_SECONDS..=MAX_TIMEDELTA_SECONDS).contains(&seconds) {
        return Err(Box::new(IoError::new(
            ErrorKind::InvalidInput,
            "TTL is outside Python datetime.timedelta's supported range",
        )));
    }

    Ok(now + seconds as f64)
}

fn box_error<E>(error: E) -> Box<dyn Error + Send + Sync>
where
    E: Error + Send + Sync + 'static,
{
    Box::new(error)
}

#[cfg(test)]
mod tests {
    use std::{
        collections::HashMap,
        convert::Infallible,
        future::Future,
        pin::pin,
        task::{Context, Poll, Waker},
    };

    use super::InMemoryCache;
    use crate::cache::base::{BaseCache, FullKey, SerializerProtocol};

    #[derive(Default)]
    struct TextSerializer;

    impl SerializerProtocol<String> for TextSerializer {
        type Error = Infallible;

        fn dumps_typed(&self, value: &String) -> Result<(String, Vec<u8>), Self::Error> {
            Ok(("text".to_owned(), value.as_bytes().to_vec()))
        }

        fn loads_typed(&self, encoding: &str, value: &[u8]) -> Result<String, Self::Error> {
            assert_eq!(encoding, "text");
            Ok(String::from_utf8_lossy(value).into_owned())
        }
    }

    fn key(namespace: &[&str], key: &str) -> FullKey {
        (
            namespace.iter().map(|part| (*part).to_owned()).collect(),
            key.to_owned(),
        )
    }

    fn block_on<F: Future>(future: F) -> F::Output {
        let waker = Waker::noop();
        let mut context = Context::from_waker(waker);
        let mut future = pin!(future);
        loop {
            match future.as_mut().poll(&mut context) {
                Poll::Ready(output) => return output,
                Poll::Pending => std::thread::yield_now(),
            }
        }
    }

    #[test]
    fn in_memory_cache_round_trips_values_by_namespace_and_key() {
        let cache = InMemoryCache::<String, TextSerializer>::new(None);
        let first = key(&["graph", "node"], "answer");
        let second = key(&["graph", "other"], "answer");
        cache
            .set(&HashMap::from([
                (first.clone(), ("forty-two".to_owned(), None)),
                (second.clone(), ("next".to_owned(), Some(30))),
            ]))
            .unwrap();

        let values = cache.get(&[first.clone(), second.clone()]).unwrap();
        assert_eq!(values.get(&first).map(String::as_str), Some("forty-two"));
        assert_eq!(values.get(&second).map(String::as_str), Some("next"));
        assert_eq!(cache.serde().dumps_typed(&"ok".to_owned()), Ok(("text".to_owned(), b"ok".to_vec())));
    }

    #[test]
    fn ttl_expiration_is_removed_and_a_fresh_write_can_replace_it() {
        let cache = InMemoryCache::<String, TextSerializer>::new(None);
        let expired = key(&["graph"], "short-lived");
        let long_lived = key(&["graph"], "long-lived");
        cache
            .set(&HashMap::from([
                (expired.clone(), ("old".to_owned(), Some(0))),
                (long_lived.clone(), ("kept".to_owned(), Some(30))),
            ]))
            .unwrap();

        let values = cache.get(&[expired.clone(), long_lived.clone()]).unwrap();
        assert!(!values.contains_key(&expired));
        assert_eq!(values.get(&long_lived).map(String::as_str), Some("kept"));

        cache
            .set(&HashMap::from([(expired.clone(), ("new".to_owned(), None))]))
            .unwrap();
        assert_eq!(
            cache
                .get(std::slice::from_ref(&expired))
                .unwrap()
                .get(&expired)
                .map(String::as_str),
            Some("new")
        );
    }

    #[test]
    fn ttl_outside_datetime_range_returns_an_error() {
        let cache = InMemoryCache::<String, TextSerializer>::new(None);
        let key = key(&["graph"], "too-long");
        let result = cache.set(&HashMap::from([(
            key.clone(),
            ("value".to_owned(), Some(86_400_000_000_000)),
        )]));

        assert!(result.is_err());
        assert!(cache.get(std::slice::from_ref(&key)).unwrap().is_empty());
    }

    #[test]
    fn ttl_datetime_boundaries_match_the_supported_integer_seconds() {
        assert!(super::ttl_expiry(1_000.0, -86_399_999_913_600).is_ok());
        assert!(super::ttl_expiry(1_000.0, 86_399_999_999_999).is_ok());
        assert!(super::ttl_expiry(1_000.0, -86_399_999_913_601).is_err());
        assert!(super::ttl_expiry(1_000.0, 86_400_000_000_000).is_err());
    }

    #[test]
    fn async_methods_match_sync_operations_and_clear_selected_namespaces() {
        let cache = InMemoryCache::<String, TextSerializer>::new(None);
        let first = key(&["graph", "one"], "answer");
        let second = key(&["graph", "two"], "answer");
        let pairs = HashMap::from([
            (first.clone(), ("one".to_owned(), None)),
            (second.clone(), ("two".to_owned(), None)),
        ]);

        block_on(cache.aset(&pairs)).unwrap();
        let values = block_on(cache.aget(&[first.clone(), second.clone()])).unwrap();
        assert_eq!(values.get(&first).map(String::as_str), Some("one"));
        assert_eq!(values.get(&second).map(String::as_str), Some("two"));

        block_on(cache.aclear(Some(std::slice::from_ref(&first.0)))).unwrap();
        assert!(cache.get(&[first]).unwrap().is_empty());
        assert_eq!(cache.get(std::slice::from_ref(&second)).unwrap().len(), 1);

        block_on(cache.aclear(None)).unwrap();
        assert!(cache.get(&[second]).unwrap().is_empty());
    }

    #[test]
    fn empty_reads_and_writes_and_unknown_clear_are_no_ops() {
        let cache = InMemoryCache::<String, TextSerializer>::new(None);
        assert!(cache.get(&[]).unwrap().is_empty());
        cache.set(&HashMap::new()).unwrap();
        cache.clear(Some(&[key(&["missing"], "namespace").0])).unwrap();
        assert!(cache.get(&[]).unwrap().is_empty());
    }
}
