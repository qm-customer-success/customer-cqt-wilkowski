# Round Trip Latency Example

This folder contains an example to measure the round-trip latency

![Architecture Diagram](round_trip.svg)

The latency is measured in 3 different ways:
* Using time measurement on the server (C++)
* Using timestamps through stream-processing (Qua)
* Measuring the gap between two digital pulses on the scope (Qua)