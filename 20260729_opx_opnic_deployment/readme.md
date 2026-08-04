# 1. OPX Validation scripts

By default, most of the scripts here use the elements `col_AOD_1`, `trig_1` and `detector` defined in `configuration.py`. Script `08_laser_stabilization_pulsed` uses `configuration_sticky.py` instead (which converts to sticky elements for using "control" ramp of the AOM element in the PID loop).

| Name | Description |
| --- | --- |
| `01a_singletone` | Plays a single continuous tone on `col_AOD_1` at a fixed frequency |
| `01b_singletone_pulse` | Pulsed single tone on `col_AOD_1`, synchronized with a digital trigger on `trig_1` |
| `01c_singletone_samecore_sameport` | Same as `01b`, but plays pulsed tones sequentially on `col_AOD_1` and a runtime copy on the same core and port |
| `01d_singletone_samecore_differentport` | Same as `01c`, but `col_AOD_1_copy` is routed to a different analog output port on the same core |
| `01e_singletone_readout` | Single-shot continuous tone on `col_AOD_1` with `detector` readout; plots the ADC trace and FFT to verify amplitude and frequency |
| `01f_singletone_sweep_phase` | Continuous tone with interactive phase updates via an input stream; uses sticky amplitude ramp-up on `col_AOD_1` |
| `01g_twotone_centered` | Two simultaneous tones on `col_AOD_1` and `col_AOD_2`, symmetrically offset above and below a shared center frequency |
| `02_multitone` | Plays all column AOD elements (`col_AOD_1` … `col_AOD_N`) plus `row_AOD` in an infinite loop |
| `07_atom_row_by_row_sorting` | Row-by-row atom rearrangement: assigns tweezers with a collision-free algorithm, chirps column AODs to target frequencies, and optionally records ADC spectrograms and occupation-matrix plots |
| `08_laser_stabilization_pulsed` | Pulsed PID feedback loop: measures detector DC, applies sticky ramp corrections on `col_AOD_1`; supports open-loop, PID, or side-by-side comparison runs |
| `09_pid_latency` | Single-shot PID iteration with timestamped measure/play on `detector` and `col_AOD_1`; prints measure-to-play latency (minus detector time-of-flight): the number is measured to be 92 ns to obtain measurement results and 248 ns for single PID iteration. |

# 2. Input stream controlled tweezer
`input_stream_tweezer` contains code that plays a tweezer minimum jerk trajectory given an input by client PC or OPNIC

# 3. OPNIC validation
`opnic_round_trip_latency` contains two pieces of code `cpu_side.cpp`/`gpu_side.cpp` which is to be compiled on the server with `build.sh` and run before executing the code on the `qop_side.py`. The code tests the round trip latency of a simple data packet between the server and OPX which should be <400 ns.
