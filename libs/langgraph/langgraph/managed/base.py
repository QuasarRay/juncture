from abc import ABC, abstractmethod
from inspect import isclass
from typing import (
    Any,
    Generic,
    TypeGuard,
    TypeVar,
)

from langgraph._internal._scratchpad import PregelScratchpad

V = TypeVar("V")
U = TypeVar("U")

__all__ = ("ManagedValueSpec", "ManagedValueMapping")


class ManagedValue(ABC, Generic[V]):
    @staticmethod
    @abstractmethod
    def get(scratchpad: PregelScratchpad) -> V: ...


ManagedValueSpec = type[ManagedValue]


def is_managed_value(value: Any) -> TypeGuard[ManagedValueSpec]:
    if not isclass(value):
        return False
    name = "_langgraph_native"
    modules = __import__("sys").modules
    native = modules.get(name)
    if native is None:
        os = __import__("os")
        library = os.environ.get("JUNCTURE_NATIVE_LIBRARY")
        if library is None:
            machinery = __import__(
                "importlib.machinery", fromlist=("EXTENSION_SUFFIXES",)
            )
            pathlib = __import__("pathlib")
            native_dirs = (
                pathlib.Path(__file__).parents[1] / ".native",
                pathlib.Path(__file__).parents[1] / "channels",
            )
            library = next(
                (
                    str(native_dir / f"{name}{suffix}")
                    for native_dir in native_dirs
                    for suffix in machinery.EXTENSION_SUFFIXES
                    if (native_dir / f"{name}{suffix}").is_file()
                ),
                None,
            )
        if library is None:
            raise ImportError("Juncture native extension is not installed")
        util = __import__("importlib.util", fromlist=("spec_from_file_location",))
        spec = util.spec_from_file_location(name, library)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load Juncture native extension from {library}")
        native = util.module_from_spec(spec)
        modules[name] = native
        try:
            spec.loader.exec_module(native)
        except BaseException:
            modules.pop(name, None)
            raise
    return native.managed_is_value(value, ManagedValue)


ManagedValueMapping = dict[str, ManagedValueSpec]
