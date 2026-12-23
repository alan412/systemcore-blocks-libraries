# Copyright (c) FIRST and other WPILib contributors.

"""What the Pigeon 2 and the Pigeon 3 have in common."""

# robotpy
import wpimath

# phoenix6
from phoenix6 import configs

from ._device import Device


class Pigeon(Device):

  def set_mount_pose(self, yaw: float, pitch: float, roll: float) -> None:
    """Sets which way the Pigeon is mounted on the robot, so that its angles are the robot's. This
    is saved on the Pigeon, and replaces the mount calibration from Phoenix Tuner X. Use the
    calibration in Phoenix Tuner X to find the angles.

    :param yaw:   The yaw of the Pigeon on the robot, in degrees.
    :param pitch: The pitch of the Pigeon on the robot, in degrees.
    :param roll:  The roll of the Pigeon on the robot, in degrees.
    """
    config = configs.MountPoseConfigs()
    config.mount_pose_yaw = yaw
    config.mount_pose_pitch = pitch
    config.mount_pose_roll = roll
    self._apply(config)

  def get_yaw(self) -> float:
    """Returns the direction that the robot is facing, in degrees. It goes up when the robot turns
    counterclockwise, and it keeps counting past 360."""
    return self.device.get_yaw().value

  def set_yaw(self, yaw: float) -> None:
    """Changes what direction the Pigeon thinks that the robot is facing.

    :param yaw: The direction that it is facing now, in degrees.
    """
    self.device.set_yaw(yaw)

  def reset_yaw(self) -> None:
    """Makes the direction that the robot is facing now 0 degrees."""
    self.device.set_yaw(0)

  def get_pitch(self) -> float:
    """Returns the pitch, in degrees."""
    return self.device.get_pitch().value

  def get_roll(self) -> float:
    """Returns the roll, in degrees."""
    return self.device.get_roll().value

  def get_rotation2d(self) -> wpimath.Rotation2d:
    """Returns the direction that the robot is facing as a Rotation2d, for field-relative driving
    and odometry."""
    return self.device.get_rotation2d()

  def get_angular_velocity_x(self) -> float:
    """Returns how fast the robot is turning around the x axis, in degrees per second."""
    return self._get_fast_value(self.device.get_angular_velocity_x_world())

  def get_angular_velocity_y(self) -> float:
    """Returns how fast the robot is turning around the y axis, in degrees per second."""
    return self._get_fast_value(self.device.get_angular_velocity_y_world())

  def get_angular_velocity_z(self) -> float:
    """Returns how fast the robot is turning around the z axis, which is how fast the yaw is
    changing, in degrees per second."""
    return self._get_fast_value(self.device.get_angular_velocity_z_world())

  def get_acceleration_x(self) -> float:
    """Returns the acceleration in the x direction, in g, including gravity."""
    return self._get_fast_value(self.device.get_acceleration_x())

  def get_acceleration_y(self) -> float:
    """Returns the acceleration in the y direction, in g, including gravity."""
    return self._get_fast_value(self.device.get_acceleration_y())

  def get_acceleration_z(self) -> float:
    """Returns the acceleration in the z direction, in g, including gravity."""
    return self._get_fast_value(self.device.get_acceleration_z())
