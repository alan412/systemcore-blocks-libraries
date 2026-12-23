# Copyright (c) FIRST and other WPILib contributors.

"""What the Talon FX and the Talon FXS have in common.

The settings come from the robot code every time it starts: the constructor resets the Talon to its
default settings. Each setter waits for the Talon to answer, so call them when the robot starts, not
every time the robot loops.
"""

# Python Standard Library
import copy
import typing

# phoenix6
from phoenix6 import controls, signals

from ._device import Device


class Talon(Device):

  def __init__(self, device, config) -> None:
    super().__init__(device)
    # All of the Talon's settings. The Talon can only be sent a whole group of settings, so each
    # setter changes its own setting in here and sends the group that it is in.
    self._config = config
    # The target of the last setpoint, for is_at_setpoint, or None if the motor doesn't have one.
    self._position_setpoint: float | None = None
    self._velocity_setpoint: float | None = None
    self._apply(self._config)

  # The group of settings for the sensor, which the Talon FX and the Talon FXS have different
  # names for.
  def _get_feedback_config(self):
    raise NotImplementedError

  def _get_slot_config(self, slot: int):
    if slot not in (0, 1, 2):
      raise ValueError(f'slot must be 0, 1, or 2, not {slot}')
    return (self._config.slot0, self._config.slot1, self._config.slot2)[slot]

  def _clear_setpoint(self) -> None:
    self._position_setpoint = None
    self._velocity_setpoint = None

  # Settings

  def set_neutral_mode(self, neutral_mode: signals.NeutralModeValue) -> None:
    """Sets what the motor does when it is stopped: BRAKE holds it in place, COAST lets it spin
    freely. The default is COAST.

    :param neutral_mode: BRAKE or COAST.
    """
    self._config.motor_output.neutral_mode = neutral_mode
    self._apply(self._config.motor_output)

  def set_inverted(self, is_inverted: bool) -> None:
    """Makes the motor turn the opposite way, so that a positive throttle or setpoint turns it
    backward. A motor that isn't inverted turns counterclockwise for a positive throttle, as seen
    from the front of the motor. It has no effect on a motor that follows another one: to invert a
    follower, use follow.

    :param is_inverted: True to turn the motor the opposite way.
    """
    self._config.motor_output.inverted = (
        signals.InvertedValue.CLOCKWISE_POSITIVE if is_inverted
        else signals.InvertedValue.COUNTER_CLOCKWISE_POSITIVE)
    self._apply(self._config.motor_output)

  def get_inverted(self) -> bool:
    """Returns whether the motor is inverted, set with set_inverted."""
    return self._config.motor_output.inverted == signals.InvertedValue.CLOCKWISE_POSITIVE

  def set_stator_current_limit(self, amps: float) -> None:
    """Limits the current in the motor, which limits how hard it can push. This keeps wheels from
    slipping and protects mechanisms that run into a hard stop. The default is 120 amps.

    :param amps: The most current in the motor, in amps.
    """
    self._config.current_limits.stator_current_limit = amps
    self._config.current_limits.stator_current_limit_enable = True
    self._apply(self._config.current_limits)

  def set_supply_current_limit(self, amps: float) -> None:
    """Limits the current that the motor can draw from the battery, which keeps it from tripping
    a breaker or browning out the robot. Until this is used, the limit is 70 amps, which is lowered
    to 40 amps after 1 second. This sets one limit that isn't lowered.

    :param amps: The most current to draw from the battery, in amps.
    """
    self._config.current_limits.supply_current_limit = amps
    self._config.current_limits.supply_current_limit_enable = True
    self._config.current_limits.supply_current_lower_time = 0
    self._apply(self._config.current_limits)

  def set_max_voltage(self, volts: float) -> None:
    """Limits the voltage that set_voltage and the setpoint methods can give the motor, which is
    useful while tuning PID on a new mechanism. It doesn't limit set_throttle. The default is 16
    volts, which is no limit.

    :param volts: The most voltage to give the motor in either direction, in volts.
    """
    self._config.voltage.peak_forward_voltage = abs(volts)
    self._config.voltage.peak_reverse_voltage = -abs(volts)
    self._apply(self._config.voltage)

  def set_ramp_rate(self, seconds: float) -> None:
    """Sets how long the motor takes to go from stopped to full power, so that it doesn't jerk.

    :param seconds: The time from stopped to full power, in seconds, from 0 to 1. 0 turns ramping
                    off.
    """
    # set_throttle uses the duty cycle, and set_voltage and the setpoints use the voltage.
    self._config.open_loop_ramps.duty_cycle_open_loop_ramp_period = seconds
    self._config.open_loop_ramps.voltage_open_loop_ramp_period = seconds
    self._config.closed_loop_ramps.voltage_closed_loop_ramp_period = seconds
    self._apply(self._config.open_loop_ramps)
    self._apply(self._config.closed_loop_ramps)

  def set_gear_ratio(self, ratio: float) -> None:
    """Sets how many times the sensor turns for each turn of the mechanism, so that positions and
    velocities are the mechanism's instead of the motor's. After set_cancoder, it is the ratio
    between the CANcoder and the mechanism, not between the motor and the mechanism.

    :param ratio: The number of rotations of the sensor for one rotation of the mechanism. For a
                  10 to 1 gearbox, use 10.
    """
    self._get_feedback_config().sensor_to_mechanism_ratio = ratio
    self._apply(self._get_feedback_config())

  def set_pid(self, p: float, i: float, d: float, slot: int = 0) -> None:
    """Sets the PID gains that the setpoint methods use to reach their target. The output of the
    PID is in volts, and the error is in rotations for a position and rotations per second for a
    velocity. Each slot has its own gains, so a mechanism can switch between sets of gains, like one
    for moving and one for holding still.

    :param p:    The proportional gain, in volts for each unit of error.
    :param i:    The integral gain.
    :param d:    The derivative gain.
    :param slot: The slot to set the gains for, 0 to 2. The setpoint methods choose the slot to use.
    """
    config = self._get_slot_config(slot)
    config.k_p = p
    config.k_i = i
    config.k_d = d
    self._apply(config)

  def set_feedforward(self, s: float, v: float, a: float, slot: int = 0) -> None:
    """Sets the feedforward gains that the setpoint methods add to the PID output. Feedforward
    gives the motor the voltage that the target needs right away, so PID only has to fix what's
    left, which makes reaching a velocity much faster and steadier.

    :param s:    The voltage it takes to start the motor moving, in volts.
    :param v:    The voltage for each rotation per second of velocity.
    :param a:    The voltage for each rotation per second squared of acceleration.
    :param slot: The slot to set the gains for, 0 to 2. The setpoint methods choose the slot to use.
    """
    config = self._get_slot_config(slot)
    config.k_s = s
    config.k_v = v
    config.k_a = a
    self._apply(config)

  def set_gravity_feedforward(
      self, g: float, gravity_type: signals.GravityTypeValue, slot: int = 0) -> None:
    """Sets the voltage that holds a mechanism up against gravity, which the setpoint methods add
    to the PID output.

    :param g:            The voltage it takes to hold the mechanism still, in volts. For an arm, it
                         is the voltage when the arm is level.
    :param gravity_type: ELEVATOR_STATIC for an elevator, which needs the same voltage everywhere.
                         ARM_COSINE for an arm, which needs less the farther it is from level. For
                         an arm, the position has to be 0 when the arm is level, and set_gear_ratio
                         has to be set so that the position is the arm's.
    :param slot:         The slot to set it for, 0 to 2. The setpoint methods choose the slot to
                         use.
    """
    config = self._get_slot_config(slot)
    config.k_g = g
    config.gravity_type = gravity_type
    self._apply(config)

  def set_motion_magic(
      self, cruise_velocity: float, acceleration: float, jerk: float = 0) -> None:
    """Sets how fast set_motion_magic_setpoint moves the mechanism. It doesn't move until this has
    been used.

    :param cruise_velocity: The highest velocity, in rotations per second.
    :param acceleration:    How quickly to speed up and slow down, in rotations per second squared.
    :param jerk:            How quickly the acceleration can change, in rotations per second cubed,
                            which makes the motion smoother. 0 is no limit.
    """
    self._config.motion_magic.motion_magic_cruise_velocity = cruise_velocity
    self._config.motion_magic.motion_magic_acceleration = acceleration
    self._config.motion_magic.motion_magic_jerk = jerk
    self._apply(self._config.motion_magic)

  def set_continuous_wrap(self, enabled: bool) -> None:
    """Makes the position setpoints go the shortest way around, for a mechanism that can turn all
    the way around, like the steering of a swerve module. Use set_gear_ratio so that one rotation
    is one rotation of the mechanism.

    :param enabled: True to go the shortest way around.
    """
    self._config.closed_loop_general.continuous_wrap = enabled
    self._apply(self._config.closed_loop_general)

  def set_soft_limits(self, reverse_limit: float, forward_limit: float) -> None:
    """Keeps the mechanism between two positions, so that an arm or elevator can't be driven past
    the end of its travel. The Talon stops the motor itself, whatever the robot code tells it to
    do.

    :param reverse_limit: The lowest position, in rotations.
    :param forward_limit: The highest position, in rotations.
    """
    config = self._config.software_limit_switch
    config.reverse_soft_limit_threshold = reverse_limit
    config.reverse_soft_limit_enable = True
    config.forward_soft_limit_threshold = forward_limit
    config.forward_soft_limit_enable = True
    self._apply(config)

  def disable_soft_limits(self) -> None:
    """Lets the mechanism move to any position again, after set_soft_limits."""
    self._config.software_limit_switch.reverse_soft_limit_enable = False
    self._config.software_limit_switch.forward_soft_limit_enable = False
    self._apply(self._config.software_limit_switch)

  def copy_settings_from(self, other: typing.Self) -> None:
    """Gives this Talon all of the settings of another one, like its neutral mode, current limits,
    and PID gains, so that a group of motors can be set up by setting up one of them. This replaces
    all of the settings of this Talon except set_inverted, since motors in a group often turn
    opposite ways. Which Talon it follows isn't copied.

    :param other: The Talon to copy the settings of.
    """
    config = copy.deepcopy(other._config)
    config.motor_output.inverted = self._config.motor_output.inverted
    self._keep_settings(config)
    self._config = config
    self._apply(self._config)

  def _keep_settings(self, config) -> None:
    """Changes the settings that copy_settings_from doesn't copy back to this Talon's."""

  # Control

  def set_throttle(self, throttle: float) -> None:
    """Runs the motor at a fraction of full power.

    :param throttle: The throttle, from -1.0 for full reverse to 1.0 for full forward.
    """
    self._clear_setpoint()
    self.device.set_throttle(throttle)

  def get_throttle(self) -> float:
    """Returns the fraction of full power that the motor is running at, from -1.0 to 1.0,
    including when a setpoint, a voltage, or another motor is controlling it."""
    return self.device.get_duty_cycle().value

  def set_voltage(self, volts: float) -> None:
    """Runs the motor at a voltage, which makes it run the same no matter how charged the battery
    is.

    :param volts: The voltage, in volts. Negative is reverse.
    """
    self._clear_setpoint()
    self.device.set_control(controls.VoltageOut(volts))

  def stop_motor(self) -> None:
    """Stops the motor. set_neutral_mode decides whether it is held in place."""
    self._clear_setpoint()
    self.device.set_control(controls.NeutralOut())

  def set_position_setpoint(self, position: float, slot: int = 0) -> None:
    """Turns the motor to the given position as fast as it can, using the gains from set_pid.

    :param position: The position, in rotations.
    :param slot:     The slot whose gains to use, 0 to 2.
    """
    self._clear_setpoint()
    self._position_setpoint = position
    self.device.set_control(controls.PositionVoltage(position, slot=slot))

  def set_motion_magic_setpoint(self, position: float, slot: int = 0) -> None:
    """Moves the motor smoothly to the given position, speeding up and slowing down as set with
    set_motion_magic, using the gains from set_pid.

    :param position: The position, in rotations.
    :param slot:     The slot whose gains to use, 0 to 2.
    """
    self._clear_setpoint()
    self._position_setpoint = position
    self.device.set_control(controls.MotionMagicVoltage(position, slot=slot))

  def set_velocity_setpoint(self, velocity: float, slot: int = 0) -> None:
    """Spins the motor at the given speed, using the gains from set_pid and set_feedforward.

    :param velocity: The speed, in rotations per second. This isn't rotations per minute: divide
                     those by 60.
    :param slot:     The slot whose gains to use, 0 to 2.
    """
    self._clear_setpoint()
    self._velocity_setpoint = velocity
    self.device.set_control(controls.VelocityVoltage(velocity, slot=slot))

  def is_at_setpoint(self, tolerance: float) -> bool:
    """Returns whether the motor has reached the target of the last setpoint. Returns False if
    the motor was last controlled some other way.

    :param tolerance: How close is close enough, in rotations for a position or rotations per
                      second for a velocity.
    """
    if self._position_setpoint is not None:
      error = self._position_setpoint - self.get_position()
      if self._config.closed_loop_general.continuous_wrap:
        error -= round(error)
    elif self._velocity_setpoint is not None:
      error = self._velocity_setpoint - self.get_velocity()
    else:
      return False
    return abs(error) <= tolerance

  def follow(self, leader: typing.Self, invert: bool = False) -> None:
    """Makes this motor do whatever another motor does, for motors that drive the same mechanism.
    Both have to be on the same CAN bus.

    :param leader: The Talon to follow.
    :param invert: Whether to turn the opposite way from the leader.
    """
    self._clear_setpoint()
    self.device.set_control(controls.Follower(
        leader.device.device_id,
        signals.MotorAlignmentValue.OPPOSED if invert else signals.MotorAlignmentValue.ALIGNED))

  # Measurements

  def get_position(self) -> float:
    """Returns the position, in rotations. It is the motor's, unless it has been changed with
    set_gear_ratio or set_cancoder."""
    return self.device.get_position().value

  def set_position(self, position: float) -> None:
    """Changes what position the Talon thinks it is at, without moving the motor. The Talon keeps
    its position when the robot code restarts, so use this to zero it when the robot starts.

    :param position: The position that it is at now, in rotations.
    """
    self.device.set_position(position)

  def get_velocity(self) -> float:
    """Returns the velocity, in rotations per second. It is the motor's, unless it has been
    changed with set_gear_ratio or set_cancoder."""
    return self.device.get_velocity().value

  def get_acceleration(self) -> float:
    """Returns the acceleration, in rotations per second squared."""
    return self.device.get_acceleration().value

  def get_voltage(self) -> float:
    """Returns the voltage that the motor is being given, in volts."""
    return self.device.get_motor_voltage().value

  def get_stator_current(self) -> float:
    """Returns the current in the motor, in amps. It goes up when the motor pushes harder, so it
    can be used to tell when a mechanism has run into something. It is negative when the motor is
    braking."""
    return self._get_fast_value(self.device.get_stator_current())

  def get_supply_current(self) -> float:
    """Returns the current that the motor is drawing from the battery, in amps."""
    return self._get_fast_value(self.device.get_supply_current())

  def get_supply_voltage(self) -> float:
    """Returns the battery voltage that the Talon measures, in volts."""
    return self.device.get_supply_voltage().value

  def get_temperature(self) -> float:
    """Returns the temperature of the Talon, in degrees Celsius."""
    return self.device.get_device_temp().value

  def is_forward_limit_closed(self) -> bool:
    """Returns whether the forward limit switch is closed. When it is, the motor can't go
    forward."""
    return self.device.get_forward_limit().value == signals.ForwardLimitValue.CLOSED_TO_GROUND

  def is_reverse_limit_closed(self) -> bool:
    """Returns whether the reverse limit switch is closed. When it is, the motor can't go
    backward."""
    return self.device.get_reverse_limit().value == signals.ReverseLimitValue.CLOSED_TO_GROUND
