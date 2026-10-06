"""app.interfaces (role-based tree) — auto-imports its contracts on package import."""
import importlib as _il
import pkgutil as _pu

for _m in _pu.iter_modules(__path__):

    _il.import_module(f'{__name__}.{_m.name}')
