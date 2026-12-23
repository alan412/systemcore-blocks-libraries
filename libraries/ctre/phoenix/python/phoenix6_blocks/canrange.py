# Copyright (c) FIRST and other WPILib contributors.

"""A CANrange that can be set up one setting at a time."""

# robotpy
import wpilib

# phoenix6
import phoenix6
from phoenix6 import configs, hardware, signals

from ._device import Device, create_config


class CANrange(Device):
  """A CTR Electronics CANrange, a distance sensor, on one of the Systemcore's CAN buses."""

  def __init__(self, can_port: wpilib.CANPort, device_id: int) -> None:
    """Creates a CANrange, a distance sensor, and resets it to its default settings, so that it only
    has the settings that the robot code gives it.

    :param can_port:  The CAN bus that the CANrange is connected to.
    :param device_id: The CAN device id of the CANrange, set with Phoenix Tuner X.
    """
    super().__init__(hardware.CANrange(device_id, phoenix6.CANBus(can_port)))
    self._config = create_config(configs.CANrangeConfiguration)
    self._apply(self._config)

  def set_detection_distance(self, distance: float) -> None:
    """Sets how close something has to be for is_detected to be true. The default is 0.4 meters.

    :param distance: The distance, in meters, from 0 to 4.
    """
    self._config.proximity_params.proximity_threshold = distance
    self._apply(self._config.proximity_params)

  def set_field_of_view(self, x_range: float, y_range: float) -> None:
    """Sets how wide an area the CANrange looks at. A narrower one keeps it from seeing things off
    to the side.

    :param x_range: The width in the x direction, in degrees, from 6.75 to 27. The default is 27.
    :param y_range: The width in the y direction, in degrees, from 6.75 to 27. The default is 27.
    """
    self._config.fov_params.fov_range_x = x_range
    self._config.fov_params.fov_range_y = y_range
    self._apply(self._config.fov_params)

  def set_update_mode(self, update_mode: signals.UpdateModeValue) -> None:
    """Sets whether the CANrange measures short distances or long ones. The default is
    SHORT_RANGE100_HZ. SHORT_RANGE_USER_FREQ works better in bright light, and LONG_RANGE_USER_FREQ
    measures farther. Those two measure 50 times per second.

    :param update_mode: The update mode.
    """
    self._config.to_f_params.update_mode = update_mode
    self._apply(self._config.to_f_params)

  def get_distance(self) -> float:
    """Returns the distance to the nearest thing in front of the CANrange, in meters."""
    return self.device.get_distance().value

  def is_detected(self) -> bool:
    """Returns whether something is closer than the distance set with set_detection_distance."""
    return self.device.get_is_detected().value

  def get_signal_strength(self) -> float:
    """Returns how strong the measurement is. Higher is more certain, and about 2500 is typical
    for something at a short distance."""
    return self.device.get_signal_strength().value
