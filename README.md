# systemcore-blocks-libraries

Tools for building 3rd party libraries for the
[Systemcore Blocks](https://github.com/wpilibsuite/systemcore-blocks-interface) programming
environment. Also contains a list of known, popular 3rd party libraries.

A library is a `.blocks_lib` file, which adds blocks, components, and samples to Blocks. See
[docs/blocks_lib_format.md](docs/blocks_lib_format.md) for the file format.

## Libraries

| Directory                 | Library        | Toolbox categories                        | Components                                                             | Samples                               |
|---------------------------|----------------|-------------------------------------------|------------------------------------------------------------------------|---------------------------------------|
| `libraries/ctre/phoenix/` | CTRE Phoenix 6 |                                           | CANcoder, CANdi, CANdle, CANrange, Pigeon2, Pigeon3, TalonFX, TalonFXS | DifferentialDriveTalonFX              |
| `libraries/rev_robotics/` | REV Robotics   | A301, CIEColor, ColorMatch, ColorSensorV3 | A301, ColorSensorV3, SparkMax                                          | DifferentialDrive301, MecanumRobot301 |

CTRE Phoenix 6 is for CTR Electronics hardware. See
[its README](libraries/ctre/phoenix/README.md) for how it is generated from `phoenix6`.

REV Robotics is the REV hardware support that used to be built in to Blocks. See
[its README](libraries/rev_robotics/README.md) for how it is generated from `robotpy-rev`.

## Examples

| Directory                   | Library             | Toolbox categories                              | Components                          | Samples    |
|-----------------------------|---------------------|-------------------------------------------------|-------------------------------------|------------|
| `examples/blocks_lib_demo/` | Blocks Demo Library | Demo Math (with Joystick Helpers), Demo Text    | LimitSwitch, Gripper                | GripperBot |
| `examples/field_sensors/`   | Field Sensors       |                                                 | BeamBreak, Bumper, UltrasonicSensor | SensorBot  |
| `examples/led_effects/`     | LED Effects         | None: its blocks are directly under LED Effects |                                     |            |
| `examples/pid_tools/`       | PID Tools           | PID Tuning                                      | SimplePID                           | PidArm     |

The examples show which parts of a library are optional. All of them except LED Effects have a
sample project, all of them except PID Tools set a `color`, and only Blocks Demo Library is
translated (English and Spanish, in `locales/`).

## Setup

Building a library needs Python 3.12 or later. Building one that downloads wheels for the robot
(`requirements.txt`), like REV Robotics, also needs an internet connection.

## Building

```bash
tools/build.sh                       # builds everything in libraries/
tools/build.sh examples/pid_tools    # builds one example
tools/build.sh examples              # builds all of the examples
tools/build.sh --force               # builds even if nothing changed
```

`build.sh` builds every library in the directories it is given. A library is a directory that has a
`metadata.json`.

A library is skipped if its `.blocks_lib` is newer than everything it is built from. Each library is
written to `build/<name>.blocks_lib`. Upload it from **Manage > Libraries...** in Blocks.

## Making your own library

Copy the example that is closest to what you need, and change its `metadata.json`, the Python
package in `python/`, and its `toolboxes/` and `components/`. The directory can be outside of this
repo: give its path to `tools/build.sh`.

For a library with many classes, `components/` and `python_data/` can be generated from the Python
modules, as is done for REV Robotics, and Blocks can make the toolbox categories from
[`python_toolbox.json`](docs/blocks_lib_format.md#python_toolboxjson).

## Updating to a new version of Blocks

This repo only uses released versions of Blocks, so that the libraries work with the version that
teams have. When there is a new
[release](https://github.com/wpilibsuite/systemcore-blocks-interface/releases):

1. Change the tag in `tools/generator_requirements.txt`. It decides which generator and which
   versions of RobotPy and the RobotPy installer are used.
2. Change the version of `robotpy-rev` in `libraries/rev_robotics/requirements.txt`, if there is one
   for the new version of RobotPy.
   Do the same for `phoenix6` in `libraries/ctre/phoenix/requirements.txt`.
3. Regenerate REV Robotics and CTRE Phoenix 6 as described in
   [REV's README](libraries/rev_robotics/README.md) and
   [CTRE's README](libraries/ctre/phoenix/README.md).
4. If a library needs something that is new in the release, change `blocksVersion` in its
   `metadata.json`.
