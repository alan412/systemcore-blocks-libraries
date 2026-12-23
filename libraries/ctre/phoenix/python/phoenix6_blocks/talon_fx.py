# Copyright (c) FIRST and other WPILib contributors.

"""A Talon FX that can be set up one setting at a time."""

# robotpy
import wpilib

# phoenix6
import phoenix6
from phoenix6 import configs, hardware, signals

from ._device import create_config
from ._talon import Talon
from .cancoder import CANcoder


class TalonFX(Talon):
  """A CTR Electronics Talon FX, the motor controller in Kraken and Falcon motors, on one of the
  Systemcore's CAN buses."""

  def __init__(self, can_port: wpilib.CANPort, device_id: int) -> None:
    """Creates a Talon FX, the motor controller in Kraken and Falcon motors, and resets it to its
    default settings, so that it only has the settings that the robot code gives it.

    :param can_port:  The CAN bus that the Talon FX is connected to.
    :param device_id: The CAN device id of the Talon FX, set with Phoenix Tuner X.
    """
    super().__init__(
        hardware.TalonFX(device_id, phoenix6.CANBus(can_port)),
        create_config(configs.TalonFXConfiguration))

  def _get_feedback_config(self) -> configs.FeedbackConfigs:
    return self._config.feedback

  def set_cancoder(self, cancoder: CANcoder) -> None:
    """Uses a CANcoder to measure the position and velocity instead of the sensor in the motor, for
    an arm or a swerve module that has to know its position when the robot starts. Both have to be
    on the same CAN bus. If the CANcoder isn't on the mechanism's own shaft, use set_gear_ratio with
    the ratio between the CANcoder and the mechanism.

    :param cancoder: The CANcoder to use.
    """
    self._config.feedback.feedback_remote_sensor_id = cancoder.device.device_id
    self._config.feedback.feedback_sensor_source = (
        signals.FeedbackSensorSourceValue.REMOTE_CANCODER)
    self._apply(self._config.feedback)
