# Copyright (c) FIRST and other WPILib contributors.

"""A CANcoder whose methods take and return plain values."""

# robotpy
import wpilib

# phoenix6
import phoenix6
from phoenix6 import configs, hardware, signals

from ._device import Device


class CANcoder(Device):
  """A CTR Electronics CANcoder, a magnetic encoder, on one of the Systemcore's CAN buses."""

  def __init__(self, can_port: wpilib.CANPort, device_id: int) -> None:
    """Creates a CANcoder, a magnetic encoder. It keeps the settings that are saved on it, like a
    magnet offset that was set with Phoenix Tuner X.

    :param can_port:  The CAN bus that the CANcoder is connected to.
    :param device_id: The CAN device id of the CANcoder, set with Phoenix Tuner X.
    """
    super().__init__(hardware.CANcoder(device_id, phoenix6.CANBus(can_port)))

  def _change_magnet_sensor(self, **settings) -> None:
    # The settings that aren't being changed might have been set with Phoenix Tuner X, so read
    # them first. If they can't be read, sending the defaults would erase them.
    config = configs.MagnetSensorConfigs()
    if self._refresh(config).is_ok():
      for name, value in settings.items():
        setattr(config, name, value)
      self._apply(config)

  def set_inverted(self, is_inverted: bool) -> None:
    """Sets which way is positive. This is saved on the CANcoder.

    :param is_inverted: False if counterclockwise is positive, or True if clockwise is, as seen
                        from the side of the CANcoder with the LED.
    """
    self._change_magnet_sensor(sensor_direction=(
        signals.SensorDirectionValue.CLOCKWISE_POSITIVE if is_inverted
        else signals.SensorDirectionValue.COUNTER_CLOCKWISE_POSITIVE))

  def set_magnet_offset(self, offset: float) -> None:
    """Sets what is added to the absolute position, so that it is 0 where you want it to be. This
    is saved on the CANcoder, and replaces an offset that was set with Phoenix Tuner X.

    :param offset: The offset, in rotations, from -1 to 1.
    """
    self._change_magnet_sensor(magnet_offset=offset)

  def get_absolute_position(self) -> float:
    """Returns the direction that the magnet is pointing, in rotations. By default it is from -0.5
    to 0.5. It is the same after the robot restarts."""
    return self.device.get_absolute_position().value

  def get_position(self) -> float:
    """Returns the position, in rotations, which counts full rotations."""
    return self.device.get_position().value

  def set_position(self, position: float) -> None:
    """Changes what get_position returns. It doesn't change the absolute position.

    :param position: The position that it is at now, in rotations.
    """
    self.device.set_position(position)

  def get_velocity(self) -> float:
    """Returns the velocity, in rotations per second."""
    return self.device.get_velocity().value

  def get_magnet_health(self) -> signals.MagnetHealthValue:
    """Returns whether the magnet is at a good distance from the CANcoder. GREEN is good, ORANGE
    works but is less accurate, and RED is too close or too far."""
    return self.device.get_magnet_health().value
