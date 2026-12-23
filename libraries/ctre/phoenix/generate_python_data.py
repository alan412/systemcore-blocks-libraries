# Copyright (c) FIRST and other WPILib contributors.

"""Generates components/ and python_data/ for the CTRE Phoenix 6 library from phoenix6.

See README.md for directions on running it.

Only the classes and enums that the library uses are written: the components below, the modules
and classes in shownCategories in python_toolbox.json, and the classes and enums that those refer
to. The rest are listed in a warning, unless they are in ignore in python_toolbox.json.
--add_unused_to_ignore adds them to ignore instead.
"""

# Python Standard Library
import argparse
import os
import sys

# phoenix6
import phoenix6.signals

LIBRARY_DIR = os.path.dirname(os.path.abspath(__file__))
# The library's own python package, which build.sh builds into a wheel.
sys.path.append(os.path.join(LIBRARY_DIR, 'python'))

# The library's python package
import phoenix6_blocks

# systemcore-blocks-python-tools modules
import component
import json_util
import robotpy_modules


def create_component(
    class_name: str, common_method_names: list[str],
    extra_args: dict[str, str] = {}) -> component.Component:
  """extra_args maps the names of the constructor args after the port to their default values."""
  return component.Component(class_name,
    expected_constructor_arg_names=['can_port', 'device_id', *extra_args],
    component_args=[
      # Phoenix 6 needs a device id, which Blocks doesn't ask for on a MotionCore CAN bus, so the
      # port only offers the Systemcore's own CAN buses.
      json_util.createArgData(
          _DEFAULT_NAMES[class_name], 'SYSTEMCORE_BUILTIN_CAN_PORT__CAN_DEVICE_ID', '0__1'),
      *(json_util.createArgData(name, '', default) for name, default in extra_args.items()),
    ],
    common_method_names=common_method_names,
    # Without this, Blocks would suggest names like my_ca_ncoder for a CANcoder.
    default_name=_DEFAULT_NAMES[class_name],
  )


# The names of the devices. Blocks suggests names for components that are made from them, like
# my_cancoder, and the ports are named for them.
_DEFAULT_NAMES = {
  'phoenix6_blocks.CANcoder': 'cancoder',
  'phoenix6_blocks.CANdi': 'candi',
  'phoenix6_blocks.CANdle': 'candle',
  'phoenix6_blocks.CANrange': 'canrange',
  'phoenix6_blocks.Pigeon2': 'pigeon2',
  'phoenix6_blocks.Pigeon3': 'pigeon3',
  'phoenix6_blocks.TalonFX': 'talon_fx',
  'phoenix6_blocks.TalonFXS': 'talon_fxs',
}

_TALON_COMMON_METHOD_NAMES = [
  'follow',
  'get_position',
  'get_velocity',
  'is_at_setpoint',
  'set_gear_ratio',
  'set_inverted',
  'set_neutral_mode',
  'set_pid',
  'set_position',
  'set_position_setpoint',
  'set_throttle',
  'set_velocity_setpoint',
  'stop_motor',
]

_PIGEON_COMMON_METHOD_NAMES = [
  'get_pitch',
  'get_roll',
  'get_rotation2d',
  'get_yaw',
  'reset_yaw',
]

COMPONENTS = {
  'phoenix6_blocks.CANcoder': create_component('phoenix6_blocks.CANcoder', [
    'get_absolute_position',
    'get_position',
    'get_velocity',
    'set_position',
  ]),
  'phoenix6_blocks.CANdi': create_component('phoenix6_blocks.CANdi', [
    'is_s1_closed',
    'is_s2_closed',
  ]),
  'phoenix6_blocks.CANdle': create_component('phoenix6_blocks.CANdle', [
    'animate_rainbow',
    'set_brightness',
    'set_color',
    'stop_all_animations',
    'turn_off',
  ]),
  'phoenix6_blocks.CANrange': create_component('phoenix6_blocks.CANrange', [
    'get_distance',
    'is_detected',
    'set_detection_distance',
  ]),
  'phoenix6_blocks.Pigeon2': create_component(
      'phoenix6_blocks.Pigeon2', _PIGEON_COMMON_METHOD_NAMES),
  'phoenix6_blocks.Pigeon3': create_component(
      'phoenix6_blocks.Pigeon3', _PIGEON_COMMON_METHOD_NAMES),
  'phoenix6_blocks.TalonFX': create_component(
      'phoenix6_blocks.TalonFX', _TALON_COMMON_METHOD_NAMES),
  # The Minion is CTR Electronics' own motor for the Talon FXS.
  'phoenix6_blocks.TalonFXS': create_component(
      'phoenix6_blocks.TalonFXS', _TALON_COMMON_METHOD_NAMES,
      {'motor_arrangement': 'MINION_JST'}),
}


def main():
  parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
  parser.add_argument('--add_unused_to_ignore', action='store_true',
      help='Add the classes and enums that are not generated, because the library does not use '
      'them, to ignore in python_toolbox.json, instead of warning about them.')
  args = parser.parse_args()

  # The generator for the built-in modules gives the phoenix6 generator the names of their classes.
  json_generator_robotpy = json_util.JsonGenerator(robotpy_modules.getRobotPyModules())
  # phoenix6.signals has the enums. The rest of phoenix6 is only used by phoenix6_blocks. The
  # generator can't handle the one class in it that isn't an enum, RGBWColor, because it can't tell
  # the types of its properties. No blocks use it, so hide it from the generator.
  del phoenix6.signals.RGBWColor
  del phoenix6.signals.rgbw_color
  json_generator_phoenix6 = json_util.JsonGenerator(
      [phoenix6.signals, phoenix6_blocks], [json_generator_robotpy], COMPONENTS)
  json_generator_phoenix6.writeBlocksLibFiles(LIBRARY_DIR, args.add_unused_to_ignore)


if __name__ == '__main__':
  main()
