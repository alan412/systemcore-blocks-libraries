# Copyright (c) FIRST and other WPILib contributors.

"""A Spark Max that can be set up one setting at a time. Most of its methods are in SparkMethods."""

# robotpy
import rev
import wpilib

from .spark_methods import SparkMethods


class SparkMax(SparkMethods, rev.SparkMax):
  """A REV Robotics Spark Max motor controller, on one of the Systemcore's CAN buses."""

  _CONFIG = rev.SparkMaxConfig

  def __init__(self, can_port: wpilib.CANPort, device_id: int,
               type: rev.SparkLowLevel.MotorType) -> None:
    """Creates a Spark Max and resets it to its default settings, so that it only has the
    settings that the robot code gives it.

    :param can_port:  The CAN bus that the Spark Max is connected to.
    :param device_id: The CAN device id of the Spark Max.
    :param type:      The kind of motor connected to the Spark Max. NEO motors are brushless.
    """
    super().__init__(can_port, device_id, type)
    self._reset_settings()

  def set_feedback_sensor(self, sensor: rev.FeedbackSensor) -> None:
    """Chooses the sensor that set_velocity_setpoint and set_relative_position_setpoint use to
    measure the motor. The default is PRIMARY_ENCODER, the encoder in a brushless motor or the
    encoder on the main port of a brushed motor. ABSOLUTE_ENCODER is an absolute encoder on the
    data port, like a Through Bore Encoder on an arm, which knows its position when the robot
    starts; read it with get_absolute_encoder_position. This is REVLib's
    closed_loop.set_feedback_sensor (closedLoop.feedbackSensor in Java and C++).

    CAN detached encoders (DETACHED_ABSOLUTE_ENCODER and DETACHED_RELATIVE_ENCODER) can't be
    chosen with this block, because they need the device id of the encoder.

    :param sensor: The sensor to use, like PRIMARY_ENCODER or ABSOLUTE_ENCODER.
    """
    config = self._CONFIG()
    config.closed_loop.set_feedback_sensor(sensor)
    self._configure(config)

  def get_absolute_encoder_position(self) -> float:
    """Returns the position of the absolute encoder on the data port, in rotations, from 0 to 1.
    Unlike the motor's encoder, it knows its position when the robot starts. This is REVLib's
    get_absolute_encoder().get_position() (getAbsoluteEncoder().getPosition() in Java and
    C++)."""
    return self.get_absolute_encoder().get_position().get()

  def get_absolute_encoder_velocity(self) -> float:
    """Returns the speed of the absolute encoder on the data port, in rotations per second (not
    rotations per minute, like get_encoder_velocity). This is REVLib's
    get_absolute_encoder().get_velocity() (getAbsoluteEncoder().getVelocity() in Java and
    C++)."""
    return self.get_absolute_encoder().get_velocity().get()

  def is_forward_limit_switch_pressed(self) -> bool:
    """Returns whether the limit switch at the forward end of the motor's travel, wired to the
    Spark Max's data port, is pressed. A pressed limit switch stops the motor going that way.
    This is REVLib's get_forward_limit_switch().get() (getForwardLimitSwitch().isPressed() in Java and
    C++)."""
    return self.get_forward_limit_switch().get().get()

  def is_reverse_limit_switch_pressed(self) -> bool:
    """Returns whether the limit switch at the reverse end of the motor's travel, wired to the
    Spark Max's data port, is pressed. A pressed limit switch stops the motor going that way.
    This is REVLib's get_reverse_limit_switch().get() (getReverseLimitSwitch().isPressed() in Java and
    C++)."""
    return self.get_reverse_limit_switch().get().get()
