"""app — application. Importing this package registers all contracts.

Role-based layout: interfaces/ (contracts) - modules/ (module configs) - impl/
(implementations). ``quarc build`` writes everything else — the IR TOMLs and
``generated/`` (DO NOT EDIT) — into the hidden ``.quarc/build/`` next to this package;
it never touches this visible tree.
"""
from . import interfaces, modules  # noqa: F401 — register contracts on import
