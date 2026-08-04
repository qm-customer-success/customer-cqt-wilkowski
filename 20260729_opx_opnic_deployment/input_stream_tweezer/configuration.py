from pathlib import Path

import numpy as np
from qualang_tools.units import unit

u = unit(coerce_to_integer=True)

######################
# Network parameters #
######################

qop_ip = "192.168.88.253"
cluster_name = "Cluster_1"
# qop_ip = "172.16.33.115"
# cluster_name = "CS_3"
qop_port = None

##################
# Tone geometry  #
##################

# Single column-AOD output (matches parent configuration.py LF_COL).
TONE_OUTPUTS = (("con1", 1, 2),)
TONES_PER_OUTPUT = 1
NUMBER_OF_TONES = 1

# Backward-compatible aliases for older scripts that only inspect FEM slots.
FEM_SLOTS = tuple(fem_slot for _, fem_slot, _ in TONE_OUTPUTS)
TONES_PER_FEM = TONES_PER_OUTPUT

MAX_NUMBER_OF_TONES = len(TONE_OUTPUTS) * TONES_PER_OUTPUT
assert 1 <= NUMBER_OF_TONES <= MAX_NUMBER_OF_TONES


tone_elements = [f"tone_{i + 1}" for i in range(NUMBER_OF_TONES)]
full_tone_IFs = (190e6 + 0.5e6 * np.arange(MAX_NUMBER_OF_TONES)).astype(int)
tone_IFs = full_tone_IFs[:NUMBER_OF_TONES]
tone_phases = np.zeros(NUMBER_OF_TONES)

# Keep the summed port output below the LF-FEM limit.
LF_DAC_LIMIT_V = 0.5
DAC_LIMIT_BACKOFF = 0.9
tone_max_amplitude = np.floor(DAC_LIMIT_BACKOFF * LF_DAC_LIMIT_V / TONES_PER_OUTPUT * 2**15) / 2**15

tone_amplitudes = [1.0] * NUMBER_OF_TONES

##################
# Pulse settings #
##################

chirp_pulse_length = 5000 * u.ms
segment_length = 1 * u.us
rampup_length = 1 * u.us
rampdown_length = rampup_length
ramp_sampling_rate = 1e9

assert chirp_pulse_length % segment_length == 0
number_of_segments = chirp_pulse_length // segment_length

save_dir = Path(__file__).parent.resolve() / "Data"
save_dir.mkdir(exist_ok=True)

#################
# Configuration #
#################

_port_cfg = {
    "offset": 0.0,
    "sampling_rate": 1e9,
    "output_mode": "direct",
    "upsampling_mode": "mw",
}


def _tone_output(index):
    return TONE_OUTPUTS[index // TONES_PER_OUTPUT]


tone_output_ports = [_tone_output(index) for index in range(NUMBER_OF_TONES)]
active_output_ports = tuple(dict.fromkeys(tone_output_ports))


def _build_controller_config():
    controllers = {}
    for controller, fem_slot, output_port in active_output_ports:
        controller_fems = controllers.setdefault(controller, {})
        controller_fems.setdefault(fem_slot, {"type": "LF", "analog_outputs": {}})
        controller_fems[fem_slot]["analog_outputs"][output_port] = dict(_port_cfg)

    return {"controllers": {controller: {"type": "opx1000", "fems": fems} for controller, fems in controllers.items()}}


controller_config = _build_controller_config()


def _blackman(duration, v_start, v_end):
    time_vector = np.arange(int(duration), dtype=float)
    return v_start + (
        time_vector / duration
        - (25 / (42 * np.pi)) * np.sin(2 * np.pi * time_vector / duration)
        + (1 / (21 * np.pi)) * np.sin(4 * np.pi * time_vector / duration)
    ) * (v_end - v_start)


def _tone_element(index):
    controller, fem_slot, output_port = _tone_output(index)
    element_name = tone_elements[index]
    return {
        "singleInput": {"port": (controller, fem_slot, output_port)},
        "intermediate_frequency": int(tone_IFs[index]),
        "operations": {
            "hold": "zero_pulse",
            "const": "const_pulse",
            "rampup": "rampup_pulse",
            "rampdown": "rampdown_pulse",
        },
        "sticky": {"analog": True},
        "core": element_name,
    }


config = controller_config | {
    "elements": {element: _tone_element(index) for index, element in enumerate(tone_elements)},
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
    },
    "waveforms": {
        "const_wf": {"type": "constant", "sample": tone_max_amplitude},
        "zero_wf": {"type": "constant", "sample": 0.0},
        "rampup_wf": {
            "type": "arbitrary",
            "samples": _blackman(rampup_length, 0.0, tone_max_amplitude),
            "sampling_rate": ramp_sampling_rate,
        },
        "rampdown_wf": {
            "type": "arbitrary",
            "samples": _blackman(rampdown_length, 0.0, -tone_max_amplitude),
            "sampling_rate": ramp_sampling_rate,
        },
    },
}
