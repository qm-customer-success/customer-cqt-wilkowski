"""OPX1000 hardware config, tweezer geometry, and pulse settings for atom sorting.

Wiring matches the bench diagram:

* LF FEM: AO3 -> SCOPE D8, AO7 -> splitter -> SCOPE 8 and AI1. Ext Trig 2.

Edit the constants in this section when a cable moves. Names derived from them
(``X_FEMS``, ``DETECTOR_*``, ``config``) follow automatically.
"""

from pathlib import Path
import yaml
import numpy as np
from qualang_tools.units import unit

u = unit(coerce_to_integer=True)
rng = np.random.default_rng()

######################
# Network parameters #
######################

# unused, but kept for reference
# qop_ip = "172.16.33.115"
# cluster_name = "CS_3"
# qop_port = None

CONTROLLER = "con1"

###########################################
# LF FEM — Ext Trig 2, tweezers           #
###########################################
# DATA_CONFIG.json was split into DATA_CONFIG_CQT.json / DATA_CONFIG_QM.json on main; this file is the CQT one.
data_config = Path(__file__).parent / "DATA_CONFIG_CQT.json"
data_config_values = yaml.safe_load(data_config.read_text())
tweezer_column_location = data_config_values["tweezer_column_location"]
tweezer_row_location = data_config_values["tweezer_row_location"]

LF_FEM_SLOT = 1
LF_FEM_X_OUTPUT_PORT = 3
LF_FEM_Y_OUTPUT_PORT = 4
LF_FEM_DETECTOR_INPUT_PORT = 1
# Cable LOOPBACK_TRIGGER_DIGITAL_OUTPUT to Ext Trig 2 when --loopback-trigger
# is set. The pulse is a digital waveform on that output.
LOOPBACK_TRIGGER_DIGITAL_OUTPUT = 4
LOOPBACK_TRIGGER_LENGTH = 16  # ns
LOOPBACK_TRIGGER_ELEMENT = "loopback_trigger"
# Dedicated TTL lines, each on its own digital output port -- not shared with
# the loopback test pin or any analog line.
IMAGING_TRIGGER_DIGITAL_OUTPUT = 3
IMAGING_TRIGGER_LENGTH = 16  # ns
ARTIQ_TRIGGER_DIGITAL_OUTPUT = 2
ARTIQ_TRIGGER_LENGTH = 16000  # ns

LF_SAMPLING_RATE = 1e9

######################
# Detector / readout #
######################

DETECTOR_CON = CONTROLLER
DETECTOR_FEM_SLOT = LF_FEM_SLOT
DETECTOR_INPUT_PORT = LF_FEM_DETECTOR_INPUT_PORT
DETECTOR_OUTPUT_PORT = LF_FEM_X_OUTPUT_PORT
DETECTOR_FEMS = [(DETECTOR_CON, DETECTOR_FEM_SLOT, DETECTOR_OUTPUT_PORT)]
DETECTOR_ANALOG_INPUTS = [(DETECTOR_CON, DETECTOR_FEM_SLOT, DETECTOR_INPUT_PORT)]

######################
# Tweezer geometry   #
######################

MAX_TWEEZERS_PER_FEM = 16

# Total tweezers per axis -- distributed across the available FEMs/ports.
# 2 is subtracted for the detector and the y tweezer
X_TWEEZERS = MAX_TWEEZERS_PER_FEM - 5
Y_TWEEZERS = 1

# X-axis (column) AOD -- list of (controller, fem_slot, output_port)
X_FEMS = [(CONTROLLER, LF_FEM_SLOT, LF_FEM_X_OUTPUT_PORT)]
# Y-axis (row) AOD -- list of (controller, fem_slot, output_port)
Y_FEMS = [(CONTROLLER, LF_FEM_SLOT, LF_FEM_Y_OUTPUT_PORT)]

# Normalized list for readout / simulation: one entry per AOD output channel.
AOD_ANALOG_OUTPUTS = X_FEMS + Y_FEMS


def _distribute_tweezers(count, num_fems, max_per_fem):
    """Spread *count* tweezers evenly across *num_fems* FEMs."""
    assert count <= num_fems * max_per_fem, (
        f"Cannot fit {count} tweezers across {num_fems} FEMs "
        f"(max {max_per_fem} each, capacity {num_fems * max_per_fem})"
    )
    base, remainder = divmod(count, num_fems)
    return [base + (1 if i < remainder else 0) for i in range(num_fems)]


x_per_fem = _distribute_tweezers(X_TWEEZERS, len(X_FEMS), MAX_TWEEZERS_PER_FEM)
y_per_fem = _distribute_tweezers(Y_TWEEZERS, len(Y_FEMS), MAX_TWEEZERS_PER_FEM)

NUM_X_TWEEZERS = X_TWEEZERS
NUM_Y_TWEEZERS = Y_TWEEZERS
newman_phases_2pi = lambda N: np.arange(N) ** 2 / (2 * N)
x_tweezer_elements = [f"x_tweezer_{i + 1}" for i in range(NUM_X_TWEEZERS)]
# sample IFs (experiment should have more sites than the tweezers)
x_tweezer_IFs = tweezer_column_location
x_tweezer_phases = newman_phases_2pi(NUM_X_TWEEZERS)
y_tweezer_elements = [f"y_tweezer_{i + 1}" for i in range(NUM_Y_TWEEZERS)]
# sample IFs (experiment should have more sites than the tweezers)
y_tweezer_IFs = tweezer_row_location
y_tweezer_phases = newman_phases_2pi(NUM_Y_TWEEZERS)

all_tweezer_elements = x_tweezer_elements + y_tweezer_elements

# Amplitude budget: all tweezers on one port sum together, so the per-tweezer
# amplitude is limited by the most-loaded FEM on each axis.
x_tweezer_max_amplitude = np.floor(0.4 / max(x_per_fem) * 2**15) / 2**15
y_tweezer_max_amplitude = np.floor(0.4 / max(y_per_fem) * 2**15) / 2**15
x_tweezer_amplitudes = [x_tweezer_max_amplitude] * NUM_X_TWEEZERS
y_tweezer_amplitudes = [y_tweezer_max_amplitude] * NUM_Y_TWEEZERS

# Referenced by the compensated chirp path in minimal_jerk.py.
chirp_pulse_amplitude = x_tweezer_max_amplitude

##################
# Pulse settings #
##################

chirp_pulse_length = 1 * u.ms
segment_length = 1 * u.us
rampup_length = 200 * u.us
rampdown_length = rampup_length
ramp_sampling_rate = 1e7

assert chirp_pulse_length % segment_length == 0
number_of_segments = chirp_pulse_length // segment_length

# ADC spectrogram window: covers ramp-up + chirp + ramp-down on the detector timeline.
readout_len = chirp_pulse_length + (rampup_length + rampdown_length) * 2

def make_run_dir(label: str) -> Path:
    """Create ``data_local/YYYYMMDD/HHMMSS_<label>/`` for one collection."""
    from datetime import datetime

    now = datetime.now()
    run_dir = (
        Path(__file__).resolve().parent.parent
        / "data_local"
        / now.strftime("%Y%m%d")
        / f"{now.strftime('%H%M%S')}_{label}"
    )
    run_dir.mkdir(parents=True, exist_ok=True)
    print(f"Saving collection to {run_dir}")
    return run_dir


#################
# Configuration #
#################

_LF_PORT_CFG = {
    "offset": 0.0,
    "sampling_rate": LF_SAMPLING_RATE,
    "output_mode": "direct",
    "upsampling_mode": "mw",
}


def _fem(controllers, slot, fem_type):
    fems = controllers.setdefault(CONTROLLER, {})
    fem = fems.setdefault(slot, {"type": fem_type, "analog_outputs": {}})
    if fem["type"] != fem_type:
        raise ValueError(f"FEM slot {slot} is both {fem['type']} and {fem_type}")
    return fem


def _lf_output(fem, port, *, shareable=False):
    port_cfg = dict(_LF_PORT_CFG)
    if shareable:
        port_cfg["shareable"] = True
    fem["analog_outputs"][port] = port_cfg


def _lf_input(fem, port):
    fem.setdefault("analog_inputs", {})[port] = {"offset": 0.0, "sampling_rate": LF_SAMPLING_RATE}


def _build_controller_config():
    """Controller ports from the wiring constants above."""
    controllers = {}
    lf_fem = _fem(controllers, LF_FEM_SLOT, "LF")
    # X tweezers and the detector measurement share AO7 (the splitter tap).
    _lf_output(lf_fem, LF_FEM_X_OUTPUT_PORT, shareable=True)
    _lf_output(lf_fem, LF_FEM_Y_OUTPUT_PORT)
    _lf_input(lf_fem, LF_FEM_DETECTOR_INPUT_PORT)
    lf_fem["digital_outputs"] = {
        LOOPBACK_TRIGGER_DIGITAL_OUTPUT: {},
        IMAGING_TRIGGER_DIGITAL_OUTPUT: {},
        ARTIQ_TRIGGER_DIGITAL_OUTPUT: {},
    }
    return {"controllers": {con: {"type": "opx1000", "fems": fems} for con, fems in controllers.items()}}


controller_config = _build_controller_config()


def _blackman(duration, v_start, v_end):
    n = int(round(duration * ramp_sampling_rate /  1e9))
    time_vector = np.arange(n, dtype = float)
    x = time_vector / n
    return v_start + (
        x
        - (25 / (42 * np.pi)) * np.sin(2 * np.pi * x)
        + (1 / (21 * np.pi)) * np.sin(4 * np.pi * x)
    ) * (v_end - v_start)


def _fem_for_index(index, per_fem):
    """Return the FEM list index for a given tweezer index."""
    cumulative = 0
    for fem_idx, count in enumerate(per_fem):
        if index < cumulative + count:
            return fem_idx
        cumulative += count
    return len(per_fem) - 1


def _tweezer_element(index, fem_list, per_fem, if_array, core):
    con, slot, port = fem_list[_fem_for_index(index, per_fem)]
    return {
        "singleInput": {"port": (con, slot, port)},
        "intermediate_frequency": int(if_array[index]),
        "operations": {
            "hold": "zero_pulse",
            "const": "const_pulse",
            "rampup": "rampup_pulse",
            "rampdown": "rampdown_pulse",
        },
        "sticky": {"analog": True},
        "core": core,
    }


_elements = {}
for _i, _name in enumerate(x_tweezer_elements):
    _elements[_name] = _tweezer_element(_i, X_FEMS, x_per_fem, x_tweezer_IFs, _name)
for _i, _name in enumerate(y_tweezer_elements):
    _elements[_name] = _tweezer_element(_i, Y_FEMS, y_per_fem, y_tweezer_IFs, y_tweezer_elements[0])
# Digital output only. Its own core so the marker plays while the detector waits.
_elements[LOOPBACK_TRIGGER_ELEMENT] = {
    "digitalInputs": {
        "trig": {
            "port": (CONTROLLER, LF_FEM_SLOT, LOOPBACK_TRIGGER_DIGITAL_OUTPUT),
            "delay": 0,
            "buffer": 0,
        }
    },
    "operations": {"pulse": LOOPBACK_TRIGGER_ELEMENT},  # qua_macros/triggers.py plays it as "pulse"
    "core": y_tweezer_elements[0],
}
_elements["detector"] = {
    "singleInput": {"port": (DETECTOR_CON, DETECTOR_FEM_SLOT, DETECTOR_OUTPUT_PORT)},
    "intermediate_frequency": 0,
    "operations": {"readout": "readout_zero_pulse"},
    "outputs": {"out1": (DETECTOR_CON, DETECTOR_FEM_SLOT, DETECTOR_INPUT_PORT)},
    "time_of_flight": 28,
    "smearing": 0,
    # 15 tweezer cores + detector + ARTIQ trigger overflow the FEM's cores; the TTL elements share this one.
    "core": "trig_core",
}

# Pure TTL, own dedicated port -- not shared with the loopback test pin or any analog line.
_elements["imaging_trigger"] = {
    "digitalInputs": {
        "trig": {
            "port": (CONTROLLER, LF_FEM_SLOT, IMAGING_TRIGGER_DIGITAL_OUTPUT),
            "delay": 0,
            "buffer": 0,
        }
    },
    "operations": {"pulse": "imaging_trigger_pulse"},
    "core": "trig_core",
}
_elements["artiq_trigger"] = {
    "digitalInputs": {
        "trig": {
            "port": (CONTROLLER, LF_FEM_SLOT, ARTIQ_TRIGGER_DIGITAL_OUTPUT),
            "delay": 0,
            "buffer": 0,
        }
    },
    "operations": {"pulse": "artiq_trigger_pulse"},
    "core": "trig_core",
}

# Use the larger of the two min amplitudes for waveform definitions.
_wf_amplitude = min(x_tweezer_max_amplitude, y_tweezer_max_amplitude)

config = controller_config | {
    "elements": _elements,
    "pulses": {
        "const_pulse": {
            "operation": "control",
            "length": segment_length,
            "waveforms": {"single": "const_wf"},
        },
        "rampup_pulse": {
            "operation": "control",
            "length": rampup_length,
            "waveforms": {"single": "rampup_wf"},
        },
        "rampdown_pulse": {
            "operation": "control",
            "length": rampdown_length,
            "waveforms": {"single": "rampdown_wf"},
        },
        "zero_pulse": {
            "operation": "control",
            "length": segment_length,
            "waveforms": {"single": "zero_wf"},
        },
        LOOPBACK_TRIGGER_ELEMENT: {
            "operation": "control",
            "length": LOOPBACK_TRIGGER_LENGTH,
            "digital_marker": LOOPBACK_TRIGGER_ELEMENT,
        },
        "readout_zero_pulse": {
            "operation": "measurement",
            "length": readout_len,
            "waveforms": {"single": "zero_wf"},
            "digital_marker": "ON",
            "integration_weights": {
                "constant": "constant_weights",
            },
        },
        "imaging_trigger_pulse": {
            "operation": "control",
            "length": IMAGING_TRIGGER_LENGTH,
            "digital_marker": "imaging_trigger_marker",
        },
        "artiq_trigger_pulse": {
            "operation": "control",
            "length": ARTIQ_TRIGGER_LENGTH,
            "digital_marker": "artiq_trigger_marker",
        },
    },
    "waveforms": {
        "const_wf": {"type": "constant", "sample": _wf_amplitude},
        "zero_wf": {"type": "constant", "sample": 0.0},
        "rampup_wf": {
            "type": "arbitrary",
            "samples": _blackman(rampup_length, 0.0, _wf_amplitude),
            "sampling_rate": ramp_sampling_rate,
        },
        "rampdown_wf": {
            "type": "arbitrary",
            "samples": _blackman(rampdown_length, 0.0, -_wf_amplitude),
            "sampling_rate": ramp_sampling_rate,
        },
    },
    "digital_waveforms": {
        LOOPBACK_TRIGGER_ELEMENT: {"samples": [(1, 0)]},
        "imaging_trigger_marker": {"samples": [(1, 0)]},
        "artiq_trigger_marker": {"samples": [(0, 8000), (1, 8000)]},
        # ADC traces are stored as zeros unless the measurement pulse names a marker.
        "ON": {"samples": [(1, 0)]},
    },
    "integration_weights": {
        "constant_weights": {
            "cosine": [(1.0, readout_len)],
            "sine": [(0.0, readout_len)],
        },
    },
}
