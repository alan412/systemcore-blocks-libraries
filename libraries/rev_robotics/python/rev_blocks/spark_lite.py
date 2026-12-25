# Copyright (c) FIRST and other WPILib contributors.

"""A Spark Lite that can be set up one setting at a time. Most of its methods are in SparkMethods."""

# robotpy
import rev
import wpilib

from .spark_methods import SparkMethods


class SparkLite(SparkMethods, rev.SparkLite):
  """A REV Robotics Spark Lite motor controller, on one of the Systemcore's CAN buses."""

  _CONFIG = rev.SparkLiteConfig

  def __init__(self, can_port: wpilib.CANPort, device_id: int,
               type: rev.SparkLowLevel.MotorType) -> None:
    """Creates a Spark Lite and resets it to its default settings, so that it only has the
    settings that the robot code gives it.

    :param can_port:  The CAN bus that the Spark Lite is connected to.
    :param device_id: The CAN device id of the Spark Lite.
    :param type:      The kind of motor connected to the Spark Lite. NEO motors are brushless.
    """
    super().__init__(can_port, device_id, type)
    self._reset_settings()
