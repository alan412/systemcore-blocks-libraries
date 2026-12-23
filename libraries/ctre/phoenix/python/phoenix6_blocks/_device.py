# Copyright (c) FIRST and other WPILib contributors.

"""What all of the devices have in common."""

# Python Standard Library
import copy

# phoenix6
import phoenix6

# How many times to try to send settings to a device, since it might still be starting up or a CAN
# message might be lost.
_CONFIG_ATTEMPTS = 5

# How many times per second a device sends a measurement that is read with _get_fast_value.
_FAST_UPDATE_HZ = 50


def create_config(config_class: type):
  """Creates a phoenix6 configuration, like TalonFXConfiguration, with the default settings.

  In phoenix6 27.0.0b1, all of the configurations of a class share the same groups of settings,
  because the groups are default values of the constructor's arguments. Without the copy, changing a
  setting of one device would also change it for the others, and for the ones created later."""
  return copy.deepcopy(config_class())


class Device:
  """Base class for the devices. Subclasses set self.device to a phoenix6.hardware device."""

  def __init__(self, device) -> None:
    self.device = device
    self._fast_signal_names: set[str] = set()

  def _apply(self, config) -> phoenix6.StatusCode:
    """Sends a phoenix6 configuration, or one group of settings from it, to the device. A group
    only changes its own settings. Phoenix reports the error itself if it fails."""
    return self._retry(lambda: self.device.configurator.apply(config))

  def _refresh(self, config) -> phoenix6.StatusCode:
    """Reads a group of settings from the device."""
    return self._retry(lambda: self.device.configurator.refresh(config))

  def _retry(self, send) -> phoenix6.StatusCode:
    for _ in range(_CONFIG_ATTEMPTS):
      status = send()
      if status.is_ok():
        break
    return status

  def _get_fast_value(self, signal: phoenix6.BaseStatusSignal):
    """Returns the value of a signal that devices only send a few times per second by default, on
    a CAN bus that isn't CAN FD. That is too slow to control a mechanism with, so the first time
    that a signal is read, this asks the device to send it more often. It isn't done for signals
    that the robot code doesn't read, to save room on the CAN bus."""
    if signal.name not in self._fast_signal_names:
      # Only try once, since it takes a while if the device isn't connected.
      self._fast_signal_names.add(signal.name)
      if signal.get_applied_update_frequency() < _FAST_UPDATE_HZ:
        signal.set_update_frequency(_FAST_UPDATE_HZ)
    return signal.value

  def is_connected(self) -> bool:
    """Returns whether the robot is hearing from the device on the CAN bus."""
    return self.device.is_connected

  def clear_sticky_faults(self) -> None:
    """Clears the device's sticky faults, which are the problems that it remembers having until
    they are cleared. Phoenix Tuner X shows them."""
    self.device.clear_sticky_faults()
