from qm import DictQuaConfig, QuantumMachinesManager
from qm.qua import *
import numpy as np

iterations = 100000
incoming_stream_id = 1
outgoing_stream_id = 1

@qua_struct
class TestPacket:
    data: QuaArray[int, 1]


with program() as prog:
    pkt = declare_struct(TestPacket)

    incoming_stream = declare_external_stream(TestPacket, incoming_stream_id, QuaStreamDirection.INCOMING)
    outgoing_stream = declare_external_stream(TestPacket, outgoing_stream_id, QuaStreamDirection.OUTGOING)

    latency_start = declare_stream()
    latency_end = declare_stream()
    i = declare(int)
    assign(pkt.data[0], 1)
    send_to_external_stream(outgoing_stream, pkt)

    with for_(i, 0, i < iterations, i + 1):
        # the first iteration is slower, skip the pulse playing
        with if_(i > 0):
            play("digital", "qe1")
            save(i, latency_start)
        receive_from_external_stream(incoming_stream, pkt)
        send_to_external_stream(outgoing_stream, pkt)
        with if_(i > 0):
            play("digital", "qe1")
            save(i, latency_end)
        
    with stream_processing():
       latency_start.timestamps().save_all("ts_start")
       latency_end.timestamps().save_all("ts_end")


opx_ip = "172.16.33.116"
opx_port = 9510
fem_index = 5

config: DictQuaConfig = {
    "controllers": {
        "con1": {
            "fems": {
                fem_index: {
                    "analog_inputs": {},
                    "analog_outputs": {1: {"offset": 0.0}},
                    "digital_inputs": {},
                    "digital_outputs": {'1': {}},
                    "type": "LF"
                },
            }
        }
    },
    "digital_waveforms": {'ON': { 'samples': [(1, 0)], },},
    "elements": {
        "qe1": {
            "intermediate_frequency": 1e6,
            "operations": {"analog": "qe1_analog_pulse", "digital": "digital_pulse"},
            "singleInput": {"port": ("con1", fem_index, 1)},
            "digitalInputs": {
                "digital": {
                    "port": ('con1', fem_index, 1),
                    "delay": 4,
                    "buffer": 0,
                },
            }
        }
    },
    "integration_weights": {},
    "mixers": {},
    "oscillators": {},
    "pulses": {
        "qe1_analog_pulse": {
            "length": 2000,
            "operation": "control",
            "waveforms": {"single": "qe1_analog_pulse_wf_I"},
        },
        'digital_pulse': {
            'length': 4,
            'operation': 'control',
            'digital_marker': 'ON',
            'waveforms': {'single': 'const_zero'}
        }
    },
    "waveforms": {"qe1_analog_pulse_wf_I": {"sample": 0.5, "type": "constant"},
                  'const_zero': {'sample': 0.0, 'type': 'constant'}}
}

qmm = QuantumMachinesManager(host=opx_ip, port=opx_port)

qm = qmm.open_qm(config, close_other_machines=True)
job = qm.execute(prog)
job.result_handles.wait_for_all_values()

latency_start = job.result_handles.get("ts_start").fetch_all(flat_struct=True)
latency_end = job.result_handles.get("ts_end").fetch_all(flat_struct=True)

latency_ns = np.mean(latency_end - latency_start)
print(f"cpu round trip latency = {latency_ns}[ns]")
