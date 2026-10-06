"""app implementations (post-build subclasses of generated bases).

Bootstraps ``sys.path`` for the hidden build root (``.quarc/build``) so ``generated.*`` imports
resolve when this package is run directly (``python run.py``) instead of via ``quarc run``
(which already sets this up for its own process). Safe to import repeatedly.
"""


def _bootstrap() -> None:
    import sys
    from pathlib import Path

    here = Path(__file__).resolve()
    for parent in here.parents:
        build_root = parent / ".quarc" / "build"
        if (build_root / "qmproject.toml").exists():
            for p in (build_root, parent):
                sp = str(p)
                if sp not in sys.path:
                    sys.path.insert(0, sp)
            return


_bootstrap()
