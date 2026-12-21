"""app implementations (post-build subclasses of generated bases).

Bootstraps ``sys.path`` for the hidden build root (``.quarc/build``) so ``generated.*`` imports
resolve when this package is run directly (``python run.py``) instead of via ``quarc run``
(which already sets this up for its own process). Safe to import repeatedly.

When a build root is already on ``sys.path`` it changes nothing. That is the case under
``quarc run``, in a deployed module, and whenever this package is an editable dependency of
another project: the project being run owns ``generated``, and adding this package's own build
would mix two generated trees.
"""


def _bootstrap() -> None:
    import sys
    from pathlib import Path

    if any(p and (Path(p) / "qmproject.toml").is_file() for p in sys.path):
        return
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
