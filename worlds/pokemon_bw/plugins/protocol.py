import logging
import sys
from random import Random
from typing import Any, TYPE_CHECKING, Callable, TypeVar, Type, ClassVar, Union
from zipfile import ZipFile
from types import FunctionType

from orjson import orjson

import settings
from BaseClasses import CollectionState, ItemClassification
from ..ndspy import codeCompression
from ..ndspy.code import Overlay, saveOverlayTable
from ..ndspy.rom import NintendoDSRom
from ..ndspy.narc import NARC
from ..patch import otpp

if TYPE_CHECKING:
    from ..rom import PokemonBWPatch
    from .. import PokemonBWWorld, PokemonBWSettings
    from ..options import PokemonBWOptions
    from ..items import PokemonBWItem
    from ..data import ExtendedRule, AccessRule
    from ..generate import SpeciesEntry
    from BaseClasses import CollectionRule
    ModifiedExtendedRule = Callable[["AccessRule", CollectionState, "PokemonBWWorld"], bool]

try:
    from ._dev import DEV
except ImportError:
    DEV = False

OptT = TypeVar("OptT")
SetT = TypeVar("SetT")


class PluginProtocol:
    name: str  # Required
    version: str  # Required
    author: str  # Required

    options_extension: Type[OptT]  # Optional, will be appended to actual options dataclass
    options: Union[OptT, "PokemonBWOptions"]  # Helper annotations
    item_name_to_id: dict[str, int]  # Optional, will be appended
    location_name_to_id: dict[str, int]  # Optional, will be appended
    settings_extension: type  # Optional, will be appended to settings group
    item_name_groups: dict[str, set[str]]  # Optional, will be appended
    location_name_groups: dict[str, set[str]]  # Optional, will be appended
