"""wps-live：在 Linux 上让很多个鼠标在 WPS 演示里实时做 PPT。"""
from .deck import Deck
from .swarm import Swarm
from .studio import Studio

__version__ = '1.1'
__all__ = ['Studio', 'Swarm', 'Deck']
