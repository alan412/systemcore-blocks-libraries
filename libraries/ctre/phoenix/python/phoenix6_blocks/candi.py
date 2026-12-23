# Copyright (c) FIRST and other WPILib contributors.

"""A CANdi that can be set up one setting at a time."""

# robotpy
import wpilib

# phoenix6
import phoenix6
from phoenix6 import configs, hardware, signals

from ._device import Device, create_config


class CANdi(Device):
  """A CTR Electronics CANdi, which connects switches and encoders to the CAN bus, on one of the
  Systemcore's CAN buses."""

  def __init__(self, can_port: wpilib.CANPort, device_id: int) -> None:
    """Creates a CANdi, which connects switches and encoders to the CAN bus, and resets it to its
    default settings, so that it only has the settings that the robot code gives it.

    :param can_port:  The CAN bus that the CANdi is connected to.
    :param device_id: The CAN device id of the CANdi, set with Phoenix Tuner X.
    """
    super().__init__(hardware.CANdi(device_id, phoenix6.CANBus(can_port)))
    self._config = create_config(configs.CANdiConfiguration)
    self._apply(self._config)

  def set_s1_close_state(self, close_state: signals.S1CloseStateValue) -> None:
    """Sets when is_s1_closed is true. The default is CLOSE_WHEN_NOT_FLOATING, which works for a
    switch that connects the signal 1 input to either ground or power.

    :param close_state: The state of the input that counts as closed.
    """
    self._config.digital_inputs.s1_close_state = close_state
    self._apply(self._config.digital_inputs)

  def is_s1_closed(self) -> bool:
    """Returns whether the switch on the signal 1 input is closed."""
    return self.device.get_s1_closed().value

  def get_s1_state(self) -> signals.S1StateValue:
    """Returns whether the signal 1 input is HIGH, LOW, or FLOATING, which is not connected."""
    return self.device.get_s1_state().value

  def get_pwm1_position(self) -> float:
    """Returns the position of a PWM encoder, like a Through Bore Encoder, on the signal 1 input, in
    rotations."""
    return self._get_fast_value(self.device.get_pwm1_position())

  def get_pwm1_velocity(self) -> float:
    """Returns the velocity of a PWM encoder on the signal 1 input, in rotations per second."""
    return self._get_fast_value(self.device.get_pwm1_velocity())

  def set_s2_close_state(self, close_state: signals.S2CloseStateValue) -> None:
    """Sets when is_s2_closed is true. The default is CLOSE_WHEN_NOT_FLOATING, which works for a
    switch that connects the signal 2 input to either ground or power.

    :param close_state: The state of the input that counts as closed.
    """
    self._config.digital_inputs.s2_close_state = close_state
    self._apply(self._config.digital_inputs)

  def is_s2_closed(self) -> bool:
    """Returns whether the switch on the signal 2 input is closed."""
    return self.device.get_s2_closed().value

  def get_s2_state(self) -> signals.S2StateValue:
    """Returns whether the signal 2 input is HIGH, LOW, or FLOATING, which is not connected."""
    return self.device.get_s2_state().value

  def get_pwm2_position(self) -> float:
    """Returns the position of a PWM encoder, like a Through Bore Encoder, on the signal 2 input, in
    rotations."""
    return self._get_fast_value(self.device.get_pwm2_position())

  def get_pwm2_velocity(self) -> float:
    """Returns the velocity of a PWM encoder on the signal 2 input, in rotations per second."""
    return self._get_fast_value(self.device.get_pwm2_velocity())

  def set_quadrature_edges_per_rotation(self, edges_per_rotation: int) -> None:
    """Sets the number of edges for each rotation of a quadrature encoder, which is 4 times its
    cycles per rotation. The default is 4096.

    :param edges_per_rotation: The number of edges for each rotation.
    """
    self._config.quadrature.quadrature_edges_per_rotation = edges_per_rotation
    self._apply(self._config.quadrature)

  def get_quadrature_position(self) -> float:
    """Returns the position of a quadrature encoder that is connected to both signal inputs, in
    rotations."""
    return self._get_fast_value(self.device.get_quadrature_position())

  def set_quadrature_position(self, position: float) -> None:
    """Changes what get_quadrature_position returns.

    :param position: The position that it is at now, in rotations.
    """
    self.device.set_quadrature_position(position)

  def get_quadrature_velocity(self) -> float:
    """Returns the velocity of a quadrature encoder that is connected to both signal inputs, in
    rotations per second."""
    return self._get_fast_value(self.device.get_quadrature_velocity())
