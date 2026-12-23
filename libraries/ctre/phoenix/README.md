# CTRE Phoenix 6 library

CTR Electronics hardware support, from [`phoenix6`](https://pypi.org/project/phoenix6/), as a third
party library. See [docs/blocks_lib_format.md](../../../docs/blocks_lib_format.md) for the file
format.

- `metadata.json` describes the library.
- `requirements.txt` lists the wheel, `phoenix6`, that `build.sh` downloads for the robot with
  `robotpy installer download`.
- `python/` is the `phoenix6_blocks` package, which `build.sh` builds into a wheel. See below.
- `components/` adds the `CANcoder`, `CANdi`, `CANdle`, `CANrange`, `Pigeon2`, `Pigeon3`, `TalonFX`,
  and `TalonFXS` components to **Components > + Component > CTRE Phoenix 6**.
- `python_data/` has the enums from `phoenix6.signals` that the components use, like
  `NeutralModeValue`.
- `python_toolbox.json` doesn't list any toolbox categories, since everything is in the components.
  `ignore` lists the enums that the library doesn't use, so that `generate_python_data.py` doesn't
  warn that they weren't generated.
- `samples/DifferentialDriveTalonFX/` is a drivetrain sample that uses two Talon FX motors.

## The `phoenix6_blocks` package

The devices in `phoenix6.hardware` are set up with configuration objects, controlled with control
request objects, and return `StatusSignal` objects, which are hard to use with blocks. The classes in
`phoenix6_blocks` have methods that take and return plain values instead, like `set_pid`,
`set_velocity_setpoint`, and `get_position`.

- Each one has a `phoenix6.hardware` device in its `device` attribute, rather than being a subclass
  of it. Phoenix calls methods like `get_position` itself and needs them to return a `StatusSignal`.
- Units are Phoenix's: rotations, rotations per second (not RPM), volts, amps, meters, and, for the
  Pigeons, degrees.
- The constructors of the Talon FX, Talon FXS, CANrange, CANdi, and CANdle reset the device to its
  default settings, so the settings always come from the robot code. **Settings made in Phoenix Tuner X
  are lost.** The CANcoder and the Pigeons keep their settings, because their calibration is done in
  Phoenix Tuner X.
- Control uses voltage. Differential mechanisms, torque current control, fused and synced CANcoders,
  Motion Magic Expo, music, and swerve aren't included.
- Some measurements, like currents, are only sent 4 times per second by default. The first time that
  one is read, the device is asked to send it 50 times per second.
- Configurations are made with `create_config`, which copies them, because in phoenix6 27.0.0b1 all of
  the configurations of a class share the same settings.

A device has to be on one of the Systemcore's own CAN buses. Phoenix needs a device id, which Blocks
doesn't ask for on a MotionCore CAN bus, and Blocks has no port for a CANivore. Blocks only offers
device ids 0 to 15.

## Generating the components

`components/` and `python_data/` are generated. Don't edit them; regenerate them with
`generate_python_data.py`, which has the component definitions. It uses the generator from the Blocks
repo, which is installed from `tools/generator_requirements.txt`. It imports `phoenix6_blocks` from
`python/`, so that doesn't need to be installed:

```bash
cd libraries/ctre/phoenix
python3.12 -m venv venv
source venv/bin/activate
pip install -r ../../../tools/generator_requirements.txt -r requirements.txt
python generate_python_data.py
```

This needs a version of Blocks after 2027.1.0-beta.1, because the generator in that version doesn't
have `default_name`, which makes Blocks suggest names like `my_cancoder` instead of `my_ca_ncoder`.

It warns about underscores in the names of some of Phoenix's enums, which the library doesn't use.
`--add_unused_to_ignore` adds the enums that the library doesn't use to `ignore`.

In `phoenix6_blocks`, import `phoenix6` and its modules, not its classes: the generator follows
imported classes, and can't handle some of Phoenix's.

`requirements.txt` is the only place with the version of `phoenix6` that is used. When it changes,
also change `version` in `metadata.json`.

## Building

From the root of this repo:

```bash
tools/build.sh libraries/ctre/phoenix
```

This builds the `phoenix6_blocks` wheel, downloads the `phoenix6` wheel, which needs an internet
connection, and creates `build/ctre_phoenix6.blocks_lib`. Upload it from **Manage > Libraries...** in
Blocks.
