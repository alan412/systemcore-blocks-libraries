# Copyright (c) FIRST and other WPILib contributors.

"""CTR Electronics Phoenix 6 devices made easier to use from blocks.

The devices in phoenix6.hardware are set up with configuration objects, are controlled with control
request objects, and return StatusSignal objects, which are all hard to use with blocks. Each class
here has a phoenix6.hardware device, in its device attribute, and has methods that take and return
plain values instead.
"""

from .cancoder import CANcoder
from .candi import CANdi
from .candle import CANdle
from .canrange import CANrange
from .pigeon2 import Pigeon2
from .pigeon3 import Pigeon3
from .talon_fx import TalonFX
from .talon_fxs import TalonFXS

__all__ = [
  'CANcoder',
  'CANdi',
  'CANdle',
  'CANrange',
  'Pigeon2',
  'Pigeon3',
  'TalonFX',
  'TalonFXS',
]
