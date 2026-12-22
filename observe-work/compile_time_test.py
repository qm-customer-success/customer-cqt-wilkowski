"""Time the OPX compile of cut-down TofExperiment programs, to find which part exceeds the OPX's ~300 s limit.

Compile only: each run is stopped right after the compile, so no RF is played and ARTIQ is not started.
Usage: python compile_time_test.py            (all variants; each takes at most ~5 min)
       python compile_time_test.py no_sort    (one variant)
"""
import os
import subprocess
import sys
import time

# name: (TofExperimentConfig overrides, debug messages on, X tones)
VARIANTS = {
    "no_sort": ({"do_sort": False}, True, 7),
    "full_chunk_11": ({}, True, 7),   # full, but with the 11-slot action chunk of the program that ran on 7 Dec
    "row_pass_2_tones": ({"do_rebalance": False}, True, 2),
    "row_pass_7_tones": ({"do_rebalance": False}, True, 7),
    "full_no_debug": ({}, False, 7),
}


class CompileOnly(Exception):
    """Raised after a successful compile so quarc never starts the program."""


def shrink_chunk(program, slots=11):
    """Resize the 512-slot action chunk (its variable and its stream type). Compile only: it no longer matches Observe."""
    script = program.qua_program.script
    arrays = [v for v in script.variables if v.size == 512]
    arrays += [t for stream in script.externalStreams for t in stream.expectedTypes if t.size == 512]
    assert len(arrays) == 2, f"expected the chunk's variable and stream type, found {len(arrays)} arrays of 512"
    for array in arrays:
        array.size = slots


def compile_variant(name):
    overrides, debug_on, x_tones = VARIANTS[name]
    os.environ["AOD_X_TWEEZERS"] = str(x_tones)   # must come before the imports below read configuration
    import quarc
    from qm import QuantumMachinesManager
    from qm.api.v2.qm_api import QmApi
    from quarc_observe import MockClassifierConfig, NoOpPlannerConfig, Observe, ObserveModuleConfig
    from quarc_observe.interfaces import FrameTransferInterface, ObserveInterface
    from shared import CURRENT_DIR, camera_config

    root = CURRENT_DIR
    import app  # noqa: F401  registers the contracts
    quarc.build(root)
    sys.path.insert(0, str(root))
    sys.path.insert(0, str(root / ".quarc" / "build"))
    from app.impl.tof_experiment import TofExperiment
    from app.modules.tof_experiment import TofExperimentConfig

    qmm_init, qm_compile = QuantumMachinesManager.__init__, QmApi.compile

    def compile_then_stop(self, program, *args, **kwargs):
        if name == "full_chunk_11":
            shrink_chunk(program)
        start = time.monotonic()
        try:
            qm_compile(self, program, *args, **kwargs)
        except Exception as e:
            print(f"RESULT {name}: FAILED after {time.monotonic() - start:.0f} s: {str(e).splitlines()[-1]}", flush=True)
            raise
        print(f"RESULT {name}: compiled in {time.monotonic() - start:.0f} s", flush=True)
        raise CompileOnly(name)

    QuantumMachinesManager.__init__ = lambda self, *a, timeout=None, **k: qmm_init(self, *a, timeout=max(timeout or 0, 600), **k)
    QmApi.compile = compile_then_stop

    camera = camera_config("teledyne")
    camera.software_trigger = True
    observe = quarc.module(Observe, target="opc",
        transport={ObserveInterface: quarc.Transport.OPNIC, FrameTransferInterface: quarc.Transport.GRPC},
        config=ObserveModuleConfig(camera_config=camera, classifier_config=MockClassifierConfig(),
                                   planner_config=NoOpPlannerConfig(), capture_last_frame=True))
    config = TofExperimentConfig(**{"do_y_pass": False, "wait_for_ttl": False, **overrides})
    experiment = quarc.module(TofExperiment, observe=observe, target="opx", config=config)
    job = quarc.run(experiment.run, root=root, debug=quarc.Debug(level=quarc.INFO, timing=True) if debug_on else None)
    job.stop()   # only reached if quarc did not go through QmApi.compile
    sys.exit("The compile hook was not used: this result is not valid.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        compile_variant(sys.argv[1])
    else:
        results = []
        for variant in VARIANTS:   # own process each: the tone count is read at import
            print(f"--- {variant}", flush=True)
            run = subprocess.run([sys.executable, __file__, variant], text=True, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT)
            lines = [line for line in run.stdout.splitlines() if line.startswith("RESULT")]
            if not lines:   # failed before the compile: show why
                print(run.stdout)
            results += lines or [f"RESULT {variant}: did not reach the compile"]
            print(results[-1], flush=True)
        print("\n=== summary\n" + "\n".join(results))
