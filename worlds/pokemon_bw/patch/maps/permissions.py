from enum import IntEnum, IntFlag

behavior_fix: dict[int, int] = {
    0x24: 0,
    0x25: 0,
    0x26: 0,
    0x27: 0,
    0x28: 0,
}


class Behavior(IntEnum):
    SOLID = 1
    """Requires flag 0x1"""
    WINTER_PATH = 2
    """Requires flag 0x8 for winter-only footprints"""
    GROUND = 3
    GRAS = 4
    """Requires flag 0x20 for displaying gras"""
    GRAS_WINTER = 5
    """Requires flag 0x20 for displaying gras"""
    DARK_GRAS = 6
    """Requires flag 0x20 for displaying gras
    Requires flag 0x4 for double battles"""
    DARK_GRAS_WINTER = 7
    """Requires flag 0x20 for displaying gras
    Requires flag 0x4 for double battles"""
    LONG_GRAS = 8
    """Requires flag 0x20 for displaying gras"""
    DARK_LONG_GRAS = 9
    """Requires flag 0x20 for displaying gras
    Requires flag 0x4 for double battles"""
    CAVE_GROUND = 0xA
    """Spawns dust clouds"""
    SAND = 0xB
    DEEP_SAND = 0xC
    """Requires flag 0x8 for dark hole"""
    UNK_0D = 0xd
    SNOW = 0xE
    """Requires flag 0x8 for footprints"""
    SNOW_NO_BIKE = 0xF
    """Requires flag 0x8 for footprints"""
    SLIDE = 0x10
    UNK_11 = 0x11
    LAKE_BORDER = 0x12
    UNK_13 = 0x13
    PUDDLE = 0x14
    RIPPLE = 0x15
    UNK_16 = 0x16
    BEACH_BORDER = 0x17
    ICE = 0x18
    SAND_PATH = 0x19
    WATERFALL = 0x1a
    UNK_1b = 0x1b
    PUDDLE_ENCOUNTER = 0x1C
    """Requires flag 0x4 for wild encounters"""
    STRENGTH_HOLE = 0x1D
    """Requires flag 0x1"""
    SEASONAL_FOOTPRINTS = 0x1E
    """Requires flag 0x8 for footprints"""
    GRAS_PATH = 0x1F
    """No encounters"""
    BRIDGE_SHADOW = 0x20
    """Spawns flying shadows"""
    GRAS_ALTERNATIVE = 0x21
    """Requires flag 0x20 for displaying gras"""
    DARK_GRAS_ALTERNATIVE = 0x22
    """Requires flag 0x20 for displaying gras
    Requires flag 0x4 for double battles"""
    CAVE_SAND = 0x23

    CHARGESTONE_FLOOR = 0x30
    UNK_31 = 0x31
    CHARGESTONE_ROCK = 0x32
    FLOAT = 0x33
    """Activates gimmick on Jet Badge gate
    Otherwise only prevents running"""

    FISHING = 0x3d
    FISHING_ALTERNATIVE = 0x3e
    FISHING_ALTERNATIVE_2 = 0x3f
    WATERFALL_ALTERNATIVE = 0x40
    """Requires flag 0x1"""
    BEACH_BORDER_ALTERNATIVE = 0x41
    DEEP_PUDDLE_BORDER = 0x42
    DIVE_SPOT = 0x43
    BEACH_BORDER_ALTERNATIVE_2 = 0x44

    SOLID_RIGHT = 0x51
    SOLID_LEFT = 0x52
    SOLID_UP = 0x53
    SOLID_DOWN = 0x54
    SOLID_RIGHT_UP = 0x55
    SOLID_LEFT_UP = 0x56
    SOLID_RIGHT_DOWN = 0x57
    SOLID_LEFT_DOWN = 0x58

    LEDGE_RIGHT = 0x72
    """Requires flag 0x1"""
    LEDGE_LEFT = 0x73
    """Requires flag 0x1"""
    LEDGE_UP = 0x74
    """Requires flag 0x1"""
    LEDGE_DOWN = 0x75
    """Requires flag 0x1"""
    SPIN_RIGHT = 0x76
    SPIN_LEFT = 0x77
    SPIN_UP = 0x78
    SPIN_DOWN = 0x79

    QUICKSAND = 0x7c

    RAPID_RIGHT = 0x94
    RAPID_LEFT = 0x95
    RAPID_UP = 0x96
    RAPID_DOWN = 0x97
    RAPID_LEFT_ALTERNATIVE = 0x98
    RAPID_RIGHT_ALTERNATIVE = 0x99
    RAPID_UP_ALTERNATIVE = 0x9a
    RAPID_DOWN_ALTERNATIVE = 0x9b
    ABYSSAL_FLOOR = 0x9c

    UNK_A0 = 0xa0
    UNK_A1 = 0xa1
    UNK_A2 = 0xa2
    RAIL_CONNECTION = 0xa3
    UNK_A4 = 0xa4
    UNK_A5 = 0xa5
    UNK_A6 = 0xa6
    UNK_A7 = 0xa7
    UNK_A8 = 0xa8

    UNK_B0 = 0xb0

    ROPE = 0xbe
    ROPE_RAMP = 0xbf

    COUNTER = 0xd4
    """Requires flag 0x1"""
    UNK_D5 = 0xd5
    PC = 0xd6
    """Requires flag 0x1"""
    UNK_D7 = 0xd7
    TV = 0xd8
    """Requires flag 0x1"""
    BOOKSHELVES = 0xd9
    """Requires flag 0x1"""
    BOOKSHELVES_ALTERNATIVE = 0xda
    """Requires flag 0x1"""
    BOOKSHELVES_ALTERNATIVE_2 = 0xdb
    """Requires flag 0x1"""
    BOOKSHELVES_ALTERNATIVE_3 = 0xdc
    """Requires flag 0x1"""
    TRASH = 0xdd
    """Requires flag 0x1"""
    TRASH_ALTERNATIVE = 0xde
    """Requires flag 0x1"""
    SHOP_SHELVES = 0xdf
    """Requires flag 0x1"""
    SHOP_SHELVES_ALTERNATIVE = 0xe0
    """Requires flag 0x1"""
    SHOP_SHELVES_ALTERNATIVE_2 = 0xe1
    """Requires flag 0x1"""
    VENDING_MACHINE = 0xe2
    """Requires flag 0x1"""

    UNK_FE = 0xfe
    UNK_FF = 0xff


class Flags(IntFlag):
    INTERACTABLE = 0x1
    SURFABLE = 0x2
    ENCOUNTERS = 0x4
    FOOTPRINTS = 0x8
    SPLASH_ANIMATION = 0x10
    GRAS_ANIMATION = 0x20
    REFLECTION = 0x40
    SHADOW = 0x80
    SHADING = 0x100
    UNKNOWN_200 = 0x200
    UNKNOWN_400 = 0x400
    UNKNOWN_800 = 0x800
    UNKNOWN_1000 = 0x1000
    UNKNOWN_2000 = 0x2000
    UNKNOWN_4000 = 0x4000
    UNKNOWN_8000 = 0x8000
