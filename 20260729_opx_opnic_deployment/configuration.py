# %%

import math
from pathlib import Path
from pprint import pprint

import numpy as np
import plotly.io as pio
from qm import *
from qm.qua import *
from qualang_tools.config.waveform_tools import drag_gaussian_pulse_waveforms
from qualang_tools.units import unit

pio.renderers.default = "browser"
u = unit(coerce_to_integer=True)


# # Slot numbers for FEMs
# LF_ROW = {4: 1}
# LF_COL = {4: 2}
# LF_TRIG = {4: [1, 8]}

# # Readout
# LF_RO = (4, 2)
# # Loopback connections for testing. Format: [(output_slot, output_port), (input_slot, input_port)]
# LF_LOOPBACK = [(4, 2), LF_RO]

# Slot numbers for FEMs
LF_ROW = {5: 3}
LF_COL = {1: 4}
# LF_ROW_2 = {5: 3}
# LF_COL_2 = {5: 4}
LF_TRIG = {1: [1, 2]}

# Readout
LF_RO = (1, 2)
# Loopback connections for testing. Format: [(output_slot, output_port), (input_slot, input_port)]
_LF_COL = list(LF_COL.items())[0]
LF_LOOPBACK = [_LF_COL, LF_RO]
# LF_LOOPBACK = [(1, 1), LF_RO]
IMAGING_TRIGGER_LENGTH = 16  # ns
ARTIQ_TRIGGER_LENGTH = 16000  # ns
ARTIQ_TRIGGER_DIGITAL_OUTPUT = 2
IMAGING_TRIGGER_DIGITAL_OUTPUT = 3

nb_of_rows = 8
nb_of_cols = nb_of_rows
total_sites = nb_of_rows * nb_of_cols
nb_of_segments = 1000

######################
# Network parameters #
######################


qop_ip = "192.168.88.238"
cluster_name = "Cluster_1"
qop_port = None

# Path to save data
save_dir = Path(__file__).parent.resolve() / "Data"
save_dir.mkdir(exist_ok=True)

default_additional_files = {
    "configuration.py": "configuration.py",
}

##########################
# Dynamic array geometry #
##########################
assert len(LF_ROW) == 1
# Maximum set by number of cores in each LF-FEM (16), 14 if using readout.
MAX_NUMBER_OF_TWEEZERS_PER_FEM = 11
total_number_of_tweezers = MAX_NUMBER_OF_TWEEZERS_PER_FEM * len(LF_COL)
combiner_rescaling = np.ones(len(LF_COL))
# Row/Column frequencies and frequency spacing for setting tweezer separation.
# column_centre_IF = 100e6
# column_spacing = 10e6
# column_IFs = np.array([column_centre_IF + i * column_spacing for i in range(total_number_of_tweezers)])
freq_range_1 = [7379e4,74246e3]
# freq_range_2 = [688e5,694e5]
freq_range_2 = [65730e3,72780e3]
no_of_tones_col = total_number_of_tweezers
no_of_tones_row = total_number_of_tweezers
# row_IFs = [756e5,763e5,
#            770e5,780e5, 784e5,
#         728e5,735e5,742e5,749e5]
start_freq_1 = int(freq_range_1[0])
end_freq_1 = int(freq_range_1[1])
start_freq_2 = int(freq_range_2[0])
end_freq_2 = int(freq_range_2[1])
# start_freq_2 = int(freq_range_2[0])
# end_freq_2 = int(freq_range_2[1])
# no_of_tones = 6
# column_IFs = np.linspace(start_freq_1, end_freq_1, no_of_tones_col)
# Tones from the array's DATA_CONFIG (the same IFs the sort uses), first N of each axis.
# This file's col port (4) is observe-work's Y port, so it takes tweezer_row_location and the
# row port (3) takes tweezer_column_location.
_data_config = __import__("json").loads(Path("/home/opxinterfacepc/Desktop/customer-cqt-wilkowski/observe-work/configuration/DATA_CONFIG_CQT.json").read_text())
# column_IFs = np.array(_data_config["tweezer_row_location"], dtype=float)[0:10]
column_IFs = np.array(_data_config["tweezer_row_location"], dtype=float)[0:22]
# column_IFs = freq_range_1
# row_IFs = freq_range_1
# row_IFs = [698e5]
# row_IFs, column_IFs = column_IFs, row_IFs
# row_IFs = np.linspace(start_freq_2, end_freq_2, no_of_tones)
# row_IFs = np.linspace(start_freq_2, end_freq_2, no_of_tones_row)
row_IFs = np.array(_data_config["tweezer_column_location"], dtype=float)[0:22]
# The slices above set the array size; the tone counts follow from them.
no_of_tones_col = len(column_IFs)
no_of_tones_row = len(row_IFs)
# phases_list = np.random.uniform(0, 1, size=total_number_of_tweezers)
# phases_list = lambda N: np.arange(N) ** 2 / (2 * N)
phases_list_1 = np.random.uniform(0, 1, size=no_of_tones_col)
phases_list_2 = np.random.uniform(0, 1, size=no_of_tones_row)
# x_phases_list = phases_list(total_number_of_tweezers)
# y_phases_list = phases_list(total_number_of_tweezers)
# phases_list = np.zeros(total_number_of_tweezers)
# duration of AOD constant pulse
aod_const_len = 20 * u.ms
rampup_length = 1 * u.us
rampdown_length = rampup_length
ramp_sampling_rate = 1e9

assert aod_const_len % nb_of_segments == 0, f"{aod_const_len=} must be divisible by {nb_of_segments=}"
overhead_per_segment = 60 * u.ns
segment_length = aod_const_len // nb_of_segments  # segment length in ns
compensated_segment_length = segment_length - overhead_per_segment
assert compensated_segment_length > 0, f"{compensated_segment_length=} must be positive"

# WARNING: total output cannot exceed 0.5V,
# must be < 0.49/MAX_NUMBER_OF_TWEEZERS_PER_FEM
chirp_pulse_amplitude = 0.07
# chirp_pulse_amplitude = 0.5 / MAX_NUMBER_OF_TWEEZERS_PER_FEM
# Per-tone amplitude of each port, independent: tones on one port add up, so keep
# (tones on that port) x amplitude < 0.49 V.
row_pulse_amplitude = 0.09
col_pulse_amplitude = 0.09

# readout length
readout_len = aod_const_len + (rampup_length + rampdown_length) * 2

# trigger length
trig_length = 1 * u.us

threshold = -0.2290

shareable = False

#################
# Configuration #
#################

############################
# Define controller config
_port_cfg = {
    "offset": 0.0,
    "sampling_rate": 1e9,
    "output_mode": "direct",
    "upsampling_mode": "mw",
    "shareable": shareable,
}


def _lf_analog_outputs(ports):
    if isinstance(ports, int):
        ports = [ports]
    return {p: dict(_port_cfg) for p in ports}


row_fem = {
    slot: {
        "type": "LF",
        "analog_outputs": _lf_analog_outputs(ports),
    }
    for slot, ports in LF_ROW.items()
}
# row_fem_2 = {
#     slot: {
#         "type": "LF",
#         "analog_outputs": _lf_analog_outputs(ports),
#     }
#     for slot, ports in LF_ROW_2.items()
# }
col_fem = {
    slot: {
        "type": "LF",
        "analog_outputs": _lf_analog_outputs(ports),
    }
    for slot, ports in LF_COL.items()
}
# col_fem_2 = {
#     slot: {
#         "type": "LF",
#         "analog_outputs": _lf_analog_outputs(ports),
#     }
#     for slot, ports in LF_COL_2.items()
# }
trig_fem = {
    slot: {
        "type": "LF",
        "digital_outputs": {
            p: {
                "shareable": shareable,
            }
            for p in ports
        },
    }
    for slot, ports in LF_TRIG.items()
}
readout_fem = {}
for slot, port in [LF_RO, LF_LOOPBACK[1]]:
    readout_fem.setdefault(slot, {"type": "LF", "analog_inputs": {}})
    readout_fem[slot]["analog_inputs"][port] = {
        "offset": 0.0,
        "sampling_rate": 1e9,
        "shareable": shareable,
    }
slot, port = LF_LOOPBACK[0]
readout_fem.setdefault(slot, {"type": "LF", "analog_inputs": {}})
readout_fem[slot]["analog_outputs"] = _lf_analog_outputs(port)


def _merge_fem(*args):
    merged = {"type": "LF", "analog_outputs": {}, "analog_inputs": {}, "digital_outputs": {}}
    for fem in args:
        if not fem:
            continue
        for key in ["analog_outputs", "analog_inputs", "digital_outputs"]:
            merged[key] |= fem.get(key, {})
    return merged


fems = {}
for slot in row_fem.keys() | col_fem.keys() | trig_fem.keys() | readout_fem.keys():
    r, c, t, ro = row_fem.get(slot), col_fem.get(slot), trig_fem.get(slot), readout_fem.get(slot)
    fems[slot] = _merge_fem(r, c, t, ro)

controller_config = {
    "controllers": {
        "con1": {
            "type": "opx1000",
            "fems": fems,
        }
    }
}


def _aod_elem(slot, port, ops, IF=200.0 * u.MHz, core=None):
    elem = {
        "singleInput": {"port": ("con1", slot, port)},
        "intermediate_frequency": IF,
        "operations": {"const": "const_pulse"} | ops,
    }
    if core:
        elem["core"] = core
    return elem


#########################
# Define logical config

# Elements
# row_elems_2 = {}
# for slot, port in LF_ROW_2.items():
#     for j, IF in enumerate(row_IFs):
#         core = f"row_AOD2_{j + 1}"
#         row_elems_2 |= {
#             core: _aod_elem(
#                 slot,
#                 port,
#                 {
#                     "rampup": "row_rampup_pulse",
#                     "rampdown": "row_rampdown_pulse",
#                 },
#                 IF=IF,
#                 core=core,
#             ),
#         }
# # Elements
row_elems = {}
for slot, port in LF_ROW.items():
    for j, IF in enumerate(row_IFs):
        core = f"row_AOD_{j + 1}"
        row_elems |= {
            core: _aod_elem(
                slot,
                port,
                {
                    "const": "row_const_pulse",
                    "rampup": "row_rampup_pulse",
                    "rampdown": "row_rampdown_pulse",
                },
                IF=IF,
                core=core,
            ),
        }
# col_elems_2 = {}
# for slot, port in LF_COL_2.items():
#     for j, IF in enumerate(column_IFs):
#         core = f"col_AOD2_{j + 1}"
#         col_elems_2 |= {
#             core: _aod_elem(
#                 slot,
#                 port,
#                 {
#                     "rampup": "col_rampup_pulse",
#                     "rampdown": "col_rampdown_pulse",
#                 },
#                 IF=IF,
#                 core=core,
#             ),
#         }

col_elems = {}
for i, (slot, port) in enumerate(LF_COL.items()):
    # for j in range(MAX_NUMBER_OF_TWEEZERS_PER_FEM):
    for j in range(len(column_IFs)):   # one col_AOD element per column IF
        tweezer_index = i * MAX_NUMBER_OF_TWEEZERS_PER_FEM + j
        IF = column_IFs[tweezer_index]
        core = f"col_AOD_{tweezer_index + 1}"
        col_elems |= {
            core: _aod_elem(
                slot,
                port,
                {
                    "const": "col_const_pulse",
                    "rampup": "col_rampup_pulse",
                    "rampdown": "col_rampdown_pulse",
                },
                IF=IF,
                core=core,
            ),
        }

# Continuous column tones for artiq_test_2.py: one sticky element per column, so a single short
# play keeps each tone on for the whole run. IFs are the experiment's column IFs (observe-work DATA_CONFIG).
_DATA_CONFIG = Path("/home/opxinterfacepc/Desktop/customer-cqt-wilkowski/observe-work/configuration/DATA_CONFIG_CQT.json")   # renamed by the main merge
col_tone_IFs = [int(f) for f in __import__("json").loads(_DATA_CONFIG.read_text())["tweezer_column_location"]]
col_tone_elements = [f"col_tone_{i + 1}" for i in range(len(col_tone_IFs))]
col_tone_phases = np.arange(len(col_tone_IFs)) ** 2 / (2 * len(col_tone_IFs))   # Newman phases: low peak of the summed tones
# All tones share one output and add up: keep the sum within ~0.4 V.
col_tone_amplitude = math.floor(0.4 / len(col_tone_IFs) * 2**15) / 2**15
_col_slot, _col_port = list(LF_COL.items())[0]
col_tone_elems = {
    name: {
        "singleInput": {"port": ("con1", _col_slot, _col_port)},
        "intermediate_frequency": IF,
        "operations": {"const": "col_tone_pulse"},
        "sticky": {"analog": True},
        "core": name,
    }
    for name, IF in zip(col_tone_elements, col_tone_IFs)
}

trig_elems = {}
for slot, ports in LF_TRIG.items():
    for i, port in enumerate(ports):
        trig_elems |= {
            f"artiq_trigger": {
                "digitalInputs": {
                    "trig": {
                        "port": ("con1", slot, port),
                        "delay": 0,
                        "buffer": 0,
                    }
                },
                "operations": {"pulse": "artiq_trigger_pulse"},
            },
            f"imaging_trigger": {
                "digitalInputs": {
                    "trig": {
                        "port": ("con1", slot, port), 
                        "delay": 0,
                        "buffer": 0,
                    }
                },
                "operations": {"pulse": "imaging_trigger_pulse"},
            },
        }

readout_elem = {
    # Analog core (needed by wait_for_trigger) + digital out on the ARTIQ TTL line,
    # so wait_for_trigger("artiq_link", pulse_to_play=...) can drive ARTIQ while waiting.
    "artiq_link": {
        "singleInput": {"port": ("con1", LF_LOOPBACK[0][0], LF_LOOPBACK[0][1])},
        "intermediate_frequency": 0,
        "digitalInputs": trig_elems["artiq_trigger"]["digitalInputs"],
        "operations": {"hold": "artiq_hold_pulse"},
    },
    "detector": {
        "singleInput": {"port": ("con1", LF_LOOPBACK[0][0], LF_LOOPBACK[0][1])},
        # same as loopback since it is already defined as an analog input in the readout_fem
        "intermediate_frequency": 0,
        "operations": {"readout": "readout_zero_pulse"},
        "outputs": {"out1": ("con1", LF_RO[0], LF_RO[1])},
        "time_of_flight": 28,
        "smearing": 0,
    },
    "loopback": {
        "singleInput": {"port": ("con1", LF_LOOPBACK[0][0], LF_LOOPBACK[0][1])},
        "intermediate_frequency": 0,
        "operations": {"readout": "readout_zero_pulse"},
        "outputs": {"out1": ("con1", LF_LOOPBACK[1][0], LF_LOOPBACK[1][1])},
        "time_of_flight": 28,
        "smearing": 0,
    },
}


# Waveforms
def blackman(t, v_start, v_end):
    """
    Amplitude waveform that minimizes the amount of side lobes in the Fourier domain.
    :param t: pulse duration [ns] (int)
    :param v_start: start amplitude [V] (float)
    :param v_end: end amplitude [V] (float)
    :return:
    """
    time_vector = np.asarray([x * 1.0 for x in range(int(t))])
    black = v_start + (
        time_vector / t
        - (25 / (42 * np.pi)) * np.sin(2 * np.pi * time_vector / t)
        + (1 / (21 * np.pi)) * np.sin(4 * np.pi * time_vector / t)
    ) * (v_end - v_start)
    return black


logical_config = {
    "elements": {
        **row_elems,
        **col_elems,
        **col_tone_elems,
        # **row_elems_2,
        # **col_elems_2,
        **trig_elems,
        **readout_elem,
    },
    "pulses": {
        "const_pulse": {"operation": "control", "length": aod_const_len, "waveforms": {"single": "const_wf"}},
        "row_const_pulse": {"operation": "control", "length": aod_const_len, "waveforms": {"single": "row_const_wf"}},
        "col_const_pulse": {"operation": "control", "length": aod_const_len, "waveforms": {"single": "col_const_wf"}},
        "col_tone_pulse": {"operation": "control", "length": 16, "waveforms": {"single": "col_tone_wf"}},
        # large-scale atom transport arbitrary waveform pulses
        "row_rampup_pulse": {
            "operation": "control",
            "length": rampup_length,
            "waveforms": {"single": "row_rampup_wf"},
        },
        "row_rampdown_pulse": {
            "operation": "control",
            "length": rampdown_length,
            "waveforms": {"single": "row_rampdown_wf"},
        },
        "col_rampup_pulse": {
            "operation": "control",
            "length": rampup_length,
            "waveforms": {"single": "col_rampup_wf"},
        },
        "col_rampdown_pulse": {
            "operation": "control",
            "length": rampdown_length,
            "waveforms": {"single": "col_rampdown_wf"},
        },
        "trig_pulse": {"operation": "control", "length": trig_length, "digital_marker": "ON"},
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
        "artiq_hold_pulse": {
            "operation": "control",
            "length": ARTIQ_TRIGGER_LENGTH,
            "waveforms": {"single": "zero_volt_wf"},
            "digital_marker": "ON",
        },
        "artiq_trigger_pulse": {
            "operation": "control",
            "length": ARTIQ_TRIGGER_LENGTH,
            "digital_marker": "artiq_trigger_marker",
        },
    },
    "waveforms": {
        "col_tone_wf": {"type": "constant", "sample": col_tone_amplitude},
        "zero_wf": {"type": "constant", "sample": 0.5},
        "zero_volt_wf": {"type": "constant", "sample": 0.0},
        "const_wf": {"type": "constant", "sample": chirp_pulse_amplitude},
        "row_const_wf": {"type": "constant", "sample": row_pulse_amplitude},
        "col_const_wf": {"type": "constant", "sample": col_pulse_amplitude},
        "row_rampup_wf": {
            "type": "arbitrary",
            "samples": blackman(
                rampup_length / (1e9 / ramp_sampling_rate),
                0.0,
                row_pulse_amplitude,
            ),
            "sampling_rate": ramp_sampling_rate,
        },
        "row_rampdown_wf": {
            "type": "arbitrary",
            "samples": blackman(
                rampdown_length / (1e9 / ramp_sampling_rate),
                row_pulse_amplitude,
                0.0,
            ),
            "sampling_rate": ramp_sampling_rate,
        },
        "col_rampup_wf": {
            "type": "arbitrary",
            "samples": blackman(
                rampup_length / (1e9 / ramp_sampling_rate),
                0.0,
                col_pulse_amplitude,
            ),
            "sampling_rate": ramp_sampling_rate,
        },
        "col_rampdown_wf": {
            "type": "arbitrary",
            "samples": blackman(
                rampdown_length / (1e9 / ramp_sampling_rate),
                col_pulse_amplitude,
                0.0,
            ),
            "sampling_rate": ramp_sampling_rate,
        },
    },
    "digital_waveforms": {"ON": {"samples": [(1, 0)]},
        "imaging_trigger_marker": {"samples": [(1, 0)]},
        "artiq_trigger_marker": {"samples": [(0, 8000), (1,8000)]},
                          },
    "integration_weights": {
        "constant_weights": {
            "cosine": [(1.0, readout_len)],
            "sine": [(0.0, readout_len)],
        },
        "cosine_weights": {
            "cosine": [(1.0, readout_len)],
            "sine": [(0.0, readout_len)],
        },
        "sine_weights": {
            "cosine": [(0.0, readout_len)],
            "sine": [(1.0, readout_len)],
        },
    },
}

config = controller_config | logical_config

# %%
