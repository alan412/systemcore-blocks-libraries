# Copyright (c) FIRST and other WPILib contributors.

"""A Talon FXS that can be set up one setting at a time."""

# robotpy
import wpilib

# phoenix6
import phoenix6
from phoenix6 import configs, hardware, signals

from ._device import create_config
from ._talon import Talon
from .cancoder import CANcoder


class TalonFXS(Talon):
  """A CTR Electronics Talon FXS, the motor controller for Minion, NEO, and brushed motors, on one
  of the Systemcore's CAN buses."""

  def __init__(self, can_port: wpilib.CANPort, device_id: int,
               motor_arrangement: signals.MotorArrangementValue) -> None:
    """Creates a Talon FXS, the motor controller for Minion, NEO, and brushed motors, and resets it
    to its default settings, so that it only has the settings that the robot code gives it.

    :param can_port:          The CAN bus that the Talon FXS is connected to.
    :param device_id:         The CAN device id of the Talon FXS, set with Phoenix Tuner X.
    :param motor_arrangement: The kind of motor connected to the Talon FXS, like MINION_JST. The
                              motor doesn't run if it is DISABLED.
    """
    config = create_config(configs.TalonFXSConfiguration)
    config.commutation.motor_arrangement = motor_arrangement
    super().__init__(hardware.TalonFXS(device_id, phoenix6.CANBus(can_port)), config)

  def _get_feedback_config(self) -> configs.ExternalFeedbackConfigs:
    return self._config.external_feedback

  def _keep_settings(self, config: configs.TalonFXSConfiguration) -> None:
    # The kind of motor comes from the constructor.
    config.commutation.motor_arrangement = self._config.commutation.motor_arrangement

  def set_brushed_motor_wiring(self, wiring: signals.BrushedMotorWiringValue) -> None:
    """Sets which two of the Talon FXS's three motor leads a brushed motor is connected to. The
    default is LEADS_A_AND_B.

    :param wiring: The leads that the motor is connected to.
    """
    self._config.commutation.brushed_motor_wiring = wiring
    self._apply(self._config.commutation)

  def set_quadrature_encoder(self, edges_per_rotation: int, is_reversed: bool = False) -> None:
    """Uses a quadrature encoder on the Talon FXS's data port to measure the position and velocity,
    instead of the sensor in the motor. A brushed motor doesn't have a sensor, so it needs this or
    set_cancoder to use setpoints.

    :param edges_per_rotation: The number of edges for each rotation of the encoder, which is 4
                               times its cycles per rotation. It is 4096 for a CTR Electronics
                               magnetic encoder.
    :param is_reversed:        True if the velocity is negative when the throttle is positive.
    """
    config = self._config.external_feedback
    config.quadrature_edges_per_rotation = edges_per_rotation
    config.sensor_phase = (
        signals.SensorPhaseValue.OPPOSED if is_reversed else signals.SensorPhaseValue.ALIGNED)
    config.external_feedback_sensor_source = signals.ExternalFeedbackSensorSourceValue.QUADRATURE
    self._apply(config)

  def set_cancoder(self, cancoder: CANcoder) -> None:
    """Uses a CANcoder to measure the position and velocity instead of the sensor in the motor, for
    an arm or a swerve module that has to know its position when the robot starts. Both have to be
    on the same CAN bus. If the CANcoder isn't on the mechanism's own shaft, use set_gear_ratio with
    the ratio between the CANcoder and the mechanism.

    :param cancoder: The CANcoder to use.
    """
    self._config.external_feedback.feedback_remote_sensor_id = cancoder.device.device_id
    self._config.external_feedback.external_feedback_sensor_source = (
        signals.ExternalFeedbackSensorSourceValue.REMOTE_CANCODER)
    self._apply(self._config.external_feedback)
