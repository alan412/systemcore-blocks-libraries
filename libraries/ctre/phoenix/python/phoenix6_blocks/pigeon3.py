# Copyright (c) FIRST and other WPILib contributors.

"""A Pigeon 3 whose methods take and return plain values."""

# robotpy
import wpilib

# phoenix6
import phoenix6
from phoenix6 import hardware

from ._pigeon import Pigeon


class Pigeon3(Pigeon):
  """A CTR Electronics Pigeon 3, a gyro and accelerometer, on one of the Systemcore's CAN buses."""

  def __init__(self, can_port: wpilib.CANPort, device_id: int) -> None:
    """Creates a Pigeon 3, a gyro and accelerometer. It keeps the settings that are saved on it,
    like a mount calibration from Phoenix Tuner X.

    :param can_port:  The CAN bus that the Pigeon 3 is connected to.
    :param device_id: The CAN device id of the Pigeon 3, set with Phoenix Tuner X.
    """
    super().__init__(hardware.Pigeon3(device_id, phoenix6.CANBus(can_port)))
