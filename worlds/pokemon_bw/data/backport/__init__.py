from typing import NamedTuple, Iterable, Literal


class ZonePort(NamedTuple):
    source_id: int
    dest_id: int = -1
    port_matrix: bool = False
    parent_zone: int = -1
    encounter_id: int = -1
    include_map_replace: bool = True
    bgm: int = 1018  # Nuvema Town bgm
    text_id: int = 62  # Let's just reuse the text file of the same map as the reused script files


class ChunkPort(NamedTuple):
    source_matrix: int
    dest_matrix: int
    zone_id: int
    include_map_replace: bool
    coords: Iterable[tuple[int, int, int, int] | tuple[int, int]]
    """Either (sourcex, sourcey, destx, desty)
    or (x, y) with both values being the same for source and dest"""


class ChunkReplace(NamedTuple):
    """For each entry:
    int for direct chunk ID
    (int, False, int, int) for matrix ID and coordinates
    (int, True, int, int) for zone ID and coordinates"""
    source: int | tuple[int, bool, int, int]
    destination: int | tuple[int, bool, int, int]


class WarpFix(NamedTuple):
    warp_1: tuple[int, int]  # (zone ID, warp ID)
    warp_2: tuple[int, int]  # (zone ID, warp ID)


class NewNPC(NamedTuple):
    zone: int
    x: int
    y: int
    z: int
    sprite: int = 181  # Traffic cone
    script: int = 2000  # The "Nothing Script"
    direction: int = 0
    flag: int = 0


class PermissionFix(NamedTuple):
    perms: int
    table: tuple[Literal["flags", "inclinations", "distances", "behavior"], ...]
    chunk: int | tuple[int, bool, int, int]
    """int for direct chunk ID
    (int, False, int, int) for matrix ID and coordinates
    (int, True, int, int) for zone ID and coordinates"""
    value_source: int | tuple[int, int]  # Direct value or copying from another tile on the same chunk
    dest: Iterable[tuple[int, int] | tuple[int, int, int, int]]
    """(x, y) for single tile
    (topleftx, toplefty, downrightx, downrighty) for rectangle to fill"""
