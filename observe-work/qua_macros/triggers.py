"""Kick off a program by waiting for the FEM external trigger."""

from configuration import LOOPBACK_TRIGGER_ELEMENT
from qm.qua import align, play, wait_for_trigger


def wait_for_external_trigger(mode: int) -> None:
    """Start the program, or block until Ext Trig 2 arrives.

    *mode* 0: the caller proceeds directly. *mode* 1: block on the detector,
    which sits on the LF FEM; ``align()`` then puts every element on the same
    timeline. *mode* 2: play ``LOOPBACK_TRIGGER_ELEMENT`` on its own core and
    then wait, so the digital edge is what releases Ext Trig 2. Cable
    ``LOOPBACK_TRIGGER_DIGITAL_OUTPUT`` to Ext Trig 2 for that path.
    """
    if mode == 0:
        return
    # play() only schedules the digital waveform, if requested. The wait_for_trigger()
    # blocks the detector core until rising edge in the Ext Trig 2.
    # align() forces all elements to the same timeline.
    if mode == 2:
        play("pulse", LOOPBACK_TRIGGER_ELEMENT)
    wait_for_trigger("detector")
    align()
