# Copyright (c) FIRST and other WPILib contributors.

"""A CANdle that can be controlled without making control requests."""

# robotpy
import wpilib

# phoenix6
import phoenix6
from phoenix6 import configs, controls, hardware, signals

from ._device import Device, create_config


class CANdle(Device):
  """A CTR Electronics CANdle, an LED controller, on one of the Systemcore's CAN buses."""

  def __init__(self, can_port: wpilib.CANPort, device_id: int) -> None:
    """Creates a CANdle, an LED controller, and resets it to its default settings, so that it only
    has the settings that the robot code gives it.

    :param can_port:  The CAN bus that the CANdle is connected to.
    :param device_id: The CAN device id of the CANdle, set with Phoenix Tuner X.
    """
    super().__init__(hardware.CANdle(device_id, phoenix6.CANBus(can_port)))
    self._config = create_config(configs.CANdleConfiguration)
    self._apply(self._config)

  def set_brightness(self, brightness: float) -> None:
    """Sets the brightness of all of the LEDs.

    :param brightness: The brightness, from 0.0 to 1.0. The default is 1.0.
    """
    self._config.led.brightness_scalar = brightness
    self._apply(self._config.led)

  def set_strip_type(self, strip_type: signals.StripTypeValue) -> None:
    """Sets the kind of LED strip that is connected to the CANdle. If the colors are wrong, try
    another one. The default is GRB.

    :param strip_type: The order of the colors in the strip.
    """
    self._config.led.strip_type = strip_type
    self._apply(self._config.led)

  def set_color(self, first_led: int, last_led: int, red: int, green: int, blue: int) -> None:
    """Sets LEDs to a color. An animation that is running on them has to be stopped first, with
    stop_animation.

    :param first_led: The first LED. 0 to 7 are on the CANdle, and a strip starts at 8.
    :param last_led:  The last LED, up to 399.
    :param red:       The amount of red, from 0 to 255.
    :param green:     The amount of green, from 0 to 255.
    :param blue:      The amount of blue, from 0 to 255.
    """
    self.device.set_control(controls.SolidColor(
        first_led, last_led, color=signals.RGBWColor(red, green, blue)))

  def turn_off(self, first_led: int, last_led: int) -> None:
    """Turns LEDs off. An animation that is running on them has to be stopped first, with
    stop_animation.

    :param first_led: The first LED. 0 to 7 are on the CANdle, and a strip starts at 8.
    :param last_led:  The last LED, up to 399.
    """
    self.set_color(first_led, last_led, 0, 0, 0)

  def stop_animation(self, slot: int = 0) -> None:
    """Stops the animation in a slot.

    :param slot: The animation slot, 0 to 7.
    """
    self.device.set_control(controls.EmptyAnimation(slot))

  def stop_all_animations(self) -> None:
    """Stops the animations in all of the slots."""
    self.device.clear_all_animations()

  def animate_rainbow(self, first_led: int, last_led: int, slot: int = 0) -> None:
    """Starts an animation of a moving rainbow. It runs until it is stopped or
    another animation is started in the same slot.

    :param first_led: The first LED. 0 to 7 are on the CANdle, and a strip starts at 8.
    :param last_led:  The last LED, up to 399.
    :param slot:      The animation slot, 0 to 7. Each slot runs one animation, so use different
                      slots to run animations on different LEDs at the same time.
    """
    self.device.set_control(controls.RainbowAnimation(
        first_led, last_led, slot=slot))

  def animate_rgb_fade(self, first_led: int, last_led: int, slot: int = 0) -> None:
    """Starts an animation of LEDs that fade between red, green, and blue. It runs until it is
    stopped or another animation is started in the same slot.

    :param first_led: The first LED. 0 to 7 are on the CANdle, and a strip starts at 8.
    :param last_led:  The last LED, up to 399.
    :param slot:      The animation slot, 0 to 7. Each slot runs one animation, so use different
                      slots to run animations on different LEDs at the same time.
    """
    self.device.set_control(controls.RgbFadeAnimation(
        first_led, last_led, slot=slot))

  def animate_fire(self, first_led: int, last_led: int, slot: int = 0) -> None:
    """Starts an animation of a flickering fire. It runs until it is stopped or
    another animation is started in the same slot.

    :param first_led: The first LED. 0 to 7 are on the CANdle, and a strip starts at 8.
    :param last_led:  The last LED, up to 399.
    :param slot:      The animation slot, 0 to 7. Each slot runs one animation, so use different
                      slots to run animations on different LEDs at the same time.
    """
    self.device.set_control(controls.FireAnimation(
        first_led, last_led, slot=slot))

  def animate_fade(self, first_led: int, last_led: int, red: int, green: int, blue: int,
                   slot: int = 0) -> None:
    """Starts an animation of LEDs that fade in and out. It runs until it is stopped or
    another animation is started in the same slot.

    :param first_led: The first LED. 0 to 7 are on the CANdle, and a strip starts at 8.
    :param last_led:  The last LED, up to 399.
    :param red:       The amount of red, from 0 to 255.
    :param green:     The amount of green, from 0 to 255.
    :param blue:      The amount of blue, from 0 to 255.
    :param slot:      The animation slot, 0 to 7. Each slot runs one animation, so use different
                      slots to run animations on different LEDs at the same time.
    """
    self.device.set_control(controls.SingleFadeAnimation(
        first_led, last_led, slot=slot, color=signals.RGBWColor(red, green, blue)))

  def animate_strobe(self, first_led: int, last_led: int, red: int, green: int, blue: int,
                     slot: int = 0) -> None:
    """Starts an animation of LEDs that flash on and off. It runs until it is stopped or
    another animation is started in the same slot.

    :param first_led: The first LED. 0 to 7 are on the CANdle, and a strip starts at 8.
    :param last_led:  The last LED, up to 399.
    :param red:       The amount of red, from 0 to 255.
    :param green:     The amount of green, from 0 to 255.
    :param blue:      The amount of blue, from 0 to 255.
    :param slot:      The animation slot, 0 to 7. Each slot runs one animation, so use different
                      slots to run animations on different LEDs at the same time.
    """
    self.device.set_control(controls.StrobeAnimation(
        first_led, last_led, slot=slot, color=signals.RGBWColor(red, green, blue)))

  def animate_larson(self, first_led: int, last_led: int, red: int, green: int, blue: int,
                     slot: int = 0) -> None:
    """Starts an animation of a light that bounces back and forth. It runs until it is stopped or
    another animation is started in the same slot.

    :param first_led: The first LED. 0 to 7 are on the CANdle, and a strip starts at 8.
    :param last_led:  The last LED, up to 399.
    :param red:       The amount of red, from 0 to 255.
    :param green:     The amount of green, from 0 to 255.
    :param blue:      The amount of blue, from 0 to 255.
    :param slot:      The animation slot, 0 to 7. Each slot runs one animation, so use different
                      slots to run animations on different LEDs at the same time.
    """
    self.device.set_control(controls.LarsonAnimation(
        first_led, last_led, slot=slot, color=signals.RGBWColor(red, green, blue)))

  def animate_color_flow(self, first_led: int, last_led: int, red: int, green: int, blue: int,
                         slot: int = 0) -> None:
    """Starts an animation of a color that fills in the LEDs one at a time. It runs until it is
    stopped or another animation is started in the same slot.

    :param first_led: The first LED. 0 to 7 are on the CANdle, and a strip starts at 8.
    :param last_led:  The last LED, up to 399.
    :param red:       The amount of red, from 0 to 255.
    :param green:     The amount of green, from 0 to 255.
    :param blue:      The amount of blue, from 0 to 255.
    :param slot:      The animation slot, 0 to 7. Each slot runs one animation, so use different
                      slots to run animations on different LEDs at the same time.
    """
    self.device.set_control(controls.ColorFlowAnimation(
        first_led, last_led, slot=slot, color=signals.RGBWColor(red, green, blue)))

  def animate_twinkle(self, first_led: int, last_led: int, red: int, green: int, blue: int,
                      slot: int = 0) -> None:
    """Starts an animation of LEDs that twinkle. It runs until it is stopped or
    another animation is started in the same slot.

    :param first_led: The first LED. 0 to 7 are on the CANdle, and a strip starts at 8.
    :param last_led:  The last LED, up to 399.
    :param red:       The amount of red, from 0 to 255.
    :param green:     The amount of green, from 0 to 255.
    :param blue:      The amount of blue, from 0 to 255.
    :param slot:      The animation slot, 0 to 7. Each slot runs one animation, so use different
                      slots to run animations on different LEDs at the same time.
    """
    self.device.set_control(controls.TwinkleAnimation(
        first_led, last_led, slot=slot, color=signals.RGBWColor(red, green, blue)))

  def get_temperature(self) -> float:
    """Returns the temperature of the CANdle, in degrees Celsius."""
    return self.device.get_device_temp().value

  def get_output_current(self) -> float:
    """Returns the current that the LEDs are drawing, in amps."""
    return self.device.get_output_current().value
