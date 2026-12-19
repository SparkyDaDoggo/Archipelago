from dataclasses import dataclass
from typing import Self, Sequence


def read_short(data: bytes | bytearray, offset=0, signed=False) -> int:
    return int.from_bytes(data[offset:offset+2], "little", signed=signed)


def read_int(data: bytes | bytearray, offset=0, signed=False) -> int:
    return int.from_bytes(data[offset:offset+4], "little", signed=signed)


def write_bytes(values: tuple[tuple[int, int, bool], ...]) -> bytes:
    return b''.join(num.to_bytes(count, "little", signed=signed) for num, count, signed in values)


@dataclass
class Zone:
    map_type: int  # 1 byte, data[0]
    npc_info_cache: int  # 1 byte, data[1]
    area: int  # 2 bytes, data[2:4]
    matrix: int  # 2 bytes, data[4:6]
    scripts: int  # 2 bytes, data[6:8]
    init_scripts: int  # 2 bytes, data[8:10]
    text: int  # 2 bytes, data[10:12]
    bgm_spring: int  # 2 bytes, data[12:14]
    bgm_summer: int  # 2 bytes, data[14:16]
    bgm_autumn: int  # 2 bytes, data[16:18]
    bgm_winter: int  # 2 bytes, data[18:20]
    encounter: int  # 2 bytes, only bits 0x1FFF, data[20:22]
    unknown: int  # (encounter >> 13) & 7
    entities: int  # 2 bytes, data[22:24]
    parent_zone: int  # 2 bytes, data[24:26]
    location_name: int  # 2 bytes, only bits 0x3FF, data[26:28]
    location_name_display: int  # (location_name >> 10) & 0x3F
    weather: int  # env_flags := 2 bytes, env_flags & 0x3F, data[28:30]
    actor_matrix: int  # (env_flags >> 6) & 7
    camera: int  # (env_flags >> 9) & 0x7F
    map_transition: int  # other_flags := 2 bytes, only bits 0x1F, data[30:32]
    bg_battle: int  # (other_flags >> 5) & 0x1F
    enable_cycling: int  # (other_flags >> 10) & 1
    enable_running: int  # (other_flags >> 11) & 1
    enable_escape_rope: int  # (other_flags >> 12) & 1
    enable_fly: int  # (other_flags >> 13) & 1
    enable_bgm_cycling: int  # (other_flags >> 14) & 1
    enable_entralink: int  # (other_flags >> 15) & 1
    matrix_cam_boundaries: int  # 2 bytes, signed, data[32:34]
    name_icon: int  # 2 bytes, only bits 0x1FFF, data[34:36]
    difficulty: int  # (name_icon >> 13) & 7
    fly_x: int  # 4 bytes, data[36:40]
    fly_y: int  # 4 bytes, data[40:44]
    fly_z: int  # 4 bytes, data[44:48]

    def to_bytes(self) -> bytes:
        assert (enc := self.encounter + (self.unknown << 13)) <= 65535, enc
        return (
            bytes((self.map_type, self.npc_info_cache)) +
            self.area.to_bytes(2, "little") +
            self.matrix.to_bytes(2, "little") +
            self.scripts.to_bytes(2, "little") +
            self.init_scripts.to_bytes(2, "little") +
            self.text.to_bytes(2, "little") +
            self.bgm_spring.to_bytes(2, "little") +
            self.bgm_summer.to_bytes(2, "little") +
            self.bgm_autumn.to_bytes(2, "little") +
            self.bgm_winter.to_bytes(2, "little") +
            enc.to_bytes(2, "little") +
            self.entities.to_bytes(2, "little") +
            self.parent_zone.to_bytes(2, "little") +
            (self.location_name + (self.location_name_display << 10)).to_bytes(2, "little") +
            (self.weather + (self.actor_matrix << 6) + (self.camera << 9)).to_bytes(2, "little") +
            (self.map_transition + (self.bg_battle << 5) +
             (self.enable_cycling << 10) + (self.enable_running << 11) +
             (self.enable_escape_rope << 12) + (self.enable_fly << 13) +
             (self.enable_bgm_cycling << 14) + (self.enable_entralink << 15)).to_bytes(2, "little") +
            self.matrix_cam_boundaries.to_bytes(2, "little", signed=True) +
            (self.name_icon + (self.difficulty << 13)).to_bytes(2, "little") +
            self.fly_x.to_bytes(4, "little") +
            self.fly_y.to_bytes(4, "little") +
            self.fly_z.to_bytes(4, "little")
        )

    @classmethod
    def from_bytes(cls, data: bytes | bytearray, entry: int = 0) -> Self:
        entry *= 48
        return cls(
            data[entry],
            data[entry+1],
            int.from_bytes(data[entry+2:entry+4], "little"),
            int.from_bytes(data[entry+4:entry+6], "little"),
            int.from_bytes(data[entry+6:entry+8], "little"),
            int.from_bytes(data[entry+8:entry+10], "little"),
            int.from_bytes(data[entry+10:entry+12], "little"),
            int.from_bytes(data[entry+12:entry+14], "little"),
            int.from_bytes(data[entry+14:entry+16], "little"),
            int.from_bytes(data[entry+16:entry+18], "little"),
            int.from_bytes(data[entry+18:entry+20], "little"),
            (encounter := int.from_bytes(data[entry+20:entry+22], "little")) & 0x1FFF,
            (encounter >> 13) & 7,
            int.from_bytes(data[entry+22:entry+24], "little"),
            int.from_bytes(data[entry+24:entry+26], "little"),
            (location_name := int.from_bytes(data[entry+26:entry+28], "little")) & 0x3FF,
            (location_name >> 10) & 0x3F,
            (env_flags := int.from_bytes(data[entry+28:entry+30], "little")) & 0x3F,
            (env_flags >> 6) & 7,
            (env_flags >> 9) & 0x7F,
            (other_flags := int.from_bytes(data[entry+30:entry+32], "little")) & 0x1F,
            (other_flags >> 5) & 0x1F,
            (other_flags >> 10) & 1,
            (other_flags >> 11) & 1,
            (other_flags >> 12) & 1,
            (other_flags >> 13) & 1,
            (other_flags >> 14) & 1,
            (other_flags >> 15) & 1,
            int.from_bytes(data[entry+32:entry+34], "little", signed=True),
            (name_icon := int.from_bytes(data[entry+34:entry+36], "little")) & 0x1FFF,
            (name_icon >> 13) & 7,
            int.from_bytes(data[entry+36:entry+40], "little"),
            int.from_bytes(data[entry+40:entry+44], "little"),
            int.from_bytes(data[entry+44:entry+48], "little"),
        )

    def copy(self) -> Self:
        return Zone(**{key: self.__dict__[key] for key in self.__annotations__})


@dataclass
class Area:
    building: int
    textures: int
    animations: int
    frames: int
    exterior: bool
    lights: int
    outlines: int
    model_colors: int

    @classmethod
    def from_bytes(cls, data: bytes | bytearray, entry: int = 0):
        entry *= 10
        return cls(
            int.from_bytes(data[entry+0:entry+2], "little"),
            int.from_bytes(data[entry+2:entry+4], "little"),
            data[entry+4],
            data[entry+5],
            bool(data[entry+6]),
            data[entry+7],
            data[entry+8],
            data[entry+9],
        )

    def to_bytes(self) -> bytes:
        return (
            self.building.to_bytes(2, "little") +
            self.textures.to_bytes(2, "little") +
            bytes((self.animations, self.frames, self.exterior, self.lights, self.outlines, self.model_colors))
        )

    def copy(self) -> Self:
        return Area(**{key: self.__dict__[key] for key in self.__annotations__})


@dataclass
class MapReplace:
    matrix: int
    layer: int
    unknown1: int
    base_container: int
    container_1: int
    container_2: int
    container_3: int
    container_4: int
    unknown2: int

    @classmethod
    def from_bytes(cls, data: bytes | bytearray, entry: int = 0):
        entry *= 16
        return cls(
            read_short(data, entry+0, False),
            data[entry+2],
            data[entry+3],
            read_short(data, entry+4, False),
            read_short(data, entry+6, False),
            read_short(data, entry+8, False),
            read_short(data, entry+10, False),
            read_short(data, entry+12, False),
            read_short(data, entry+14, False),
        )

    def to_bytes(self) -> bytes:
        return write_bytes((
            (self.matrix, 2, False),
            (self.layer, 1, False),
            (self.unknown1, 1, False),
            (self.base_container, 2, False),
            (self.container_1, 2, False),
            (self.container_2, 2, False),
            (self.container_3, 2, False),
            (self.container_4, 2, False),
            (self.unknown2, 2, False),
        ))

    def copy(self) -> Self:
        return MapReplace(**{key: self.__dict__[key] for key in self.__annotations__})


def unpack_gf_container(data: bytes | bytearray) -> tuple[Sequence[bytes], bytes]:
    signature = data[:2]
    count = read_short(data, 2, False)
    offsets = tuple(read_int(data, 4 + 4*i, False) for i in range(count + 1))
    return tuple(data[offsets[i]:offsets[i+1]] for i in range(count)), signature


def pack_gf_container(data: Sequence[bytes], signature: bytes) -> bytes:
    header_length = len(data) * 4 + 8
    header = signature + write_bytes((
        (len(data), 2, False),
        (header_length, 4, False),
    ))
    body = b''
    for i in range(len(data)):
        body += data[i]
        header += write_bytes(((len(body) + header_length, 4, False), ))
    return header + body


@dataclass
class Permissions:
    # Everything 2 bytes, but in certain order
    width: int
    height: int
    unknown: list[bytes]
    inclinations: list[int]
    distances: list[int]
    behaviors: list[int]
    flags: list[int]
    corner_top_incs: list[int]
    corner_bottom_incs: list[int]
    corner_top_dists: list[int]
    corner_bottom_dists: list[int]

    def to_bytes(self) -> bytes:
        start = (self.width + (self.height << 16)).to_bytes(4, "little")
        if not self.unknown:
            tiles = b''.join(
                (self.inclinations[i] + (self.distances[i] << 16) +
                 (self.behaviors[i] << 32) + (self.flags[i] << 48)).to_bytes(8, "little")
                for i in range(self.width * self.height)
            )
        else:
            tiles = b''.join(
                self.unknown[i] + (self.behaviors[i] + (self.flags[i] << 16)).to_bytes(4, "little")
                for i in range(self.width * self.height)
            )
        corners = b''.join(
            (self.corner_top_incs[i] + (self.corner_bottom_incs[i] << 16) +
             (self.corner_top_dists[i] << 32) + (self.corner_bottom_dists[i] << 48)).to_bytes(8, "little")
            for i in range(len(self.corner_top_incs))
        )
        return start + tiles + corners

    @classmethod
    def from_bytes(cls, data: bytes | bytearray, signature: bytes, offset: int = 0, offset_end: int = 0):
        offset_end = offset_end or len(data)
        width = int.from_bytes(data[offset+0:offset+2], "little")
        height = int.from_bytes(data[offset+2:offset+4], "little")
        if signature == b'RD':
            corner_offset = offset + 24 * width * height + 4
            unknown = [b''] * (width * height)
            inclinations = []
            distances = []
            behaviors = [0] * (width * height)
            flags = [0] * (width * height)
            for i in range(width * height):
                unknown[i] = data[offset+24*i+4:offset+24*i+24]
                behaviors[i] = int.from_bytes(data[offset+24*i+24:offset+24*i+26], "little")
                flags[i] = int.from_bytes(data[offset+24*i+26:offset+24*i+28], "little")
        else:
            corner_offset = offset + 8 * width * height + 4
            unknown = []
            inclinations = [0] * (width * height)
            distances = [0] * (width * height)
            behaviors = [0] * (width * height)
            flags = [0] * (width * height)
            for i in range(width * height):
                inclinations[i] = int.from_bytes(data[offset+8*i+4:offset+8*i+6], "little")
                distances[i] = int.from_bytes(data[offset+8*i+6:offset+8*i+8], "little")
                behaviors[i] = int.from_bytes(data[offset+8*i+8:offset+8*i+10], "little")
                flags[i] = int.from_bytes(data[offset+8*i+10:offset+8*i+12], "little")
        corner_count = (offset_end - corner_offset) // 8
        corner_top_incs = [0] * corner_count
        corner_bottom_incs = [0] * corner_count
        corner_top_dists = [0] * corner_count
        corner_bottom_dists = [0] * corner_count
        for i in range(corner_count):
            corner_top_incs[i] = int.from_bytes(data[corner_offset+8*i+0:corner_offset+8*i+2], "little")
            corner_bottom_incs[i] = int.from_bytes(data[corner_offset+8*i+2:corner_offset+8*i+4], "little")
            corner_top_dists[i] = int.from_bytes(data[corner_offset+8*i+4:corner_offset+8*i+6], "little")
            corner_bottom_dists[i] = int.from_bytes(data[corner_offset+8*i+6:corner_offset+8*i+8], "little")
        return cls(
            width, height,
            unknown,
            inclinations, distances, behaviors, flags,
            corner_top_incs, corner_bottom_incs, corner_top_dists, corner_bottom_dists,
        )


@dataclass
class BuildingProperties:
    # Cannot figure out how to handle fx<1.19.12> in Python
    x: bytes
    y: bytes
    z: bytes
    rotation: int
    id: int

    @classmethod
    def from_bytes(cls, data: bytes | bytearray, offset=0):
        return cls(
            data[offset:offset+4],
            data[offset+4:offset+8],
            data[offset+8:offset+12],
            int.from_bytes(data[offset+12:offset+14], "little"),
            int.from_bytes(data[offset+14:offset+16], "big"),
        )

    def to_bytes(self) -> bytes:
        return self.x + self.y + self.z + self.rotation.to_bytes(2, "little") + self.id.to_bytes(2, "big")


@dataclass
class Buildings:
    # count: int
    props: list[BuildingProperties]

    @classmethod
    def from_bytes(cls, data: bytes | bytearray, offset=0):
        return cls(
            # (count := int.from_bytes(data[offset:offset+4], "little")),
            [BuildingProperties.from_bytes(data, offset+4+i*16)
             for i in range(int.from_bytes(data[offset:offset+4], "little"))],
        )

    def to_bytes(self) -> bytes:
        return len(self.props).to_bytes(4, "little") + b''.join(p.to_bytes() for p in self.props)
        # return b''.join(p.to_bytes() for p in self.props)


@dataclass
class Container:
    signature: bytes
    model: bytes
    permissions: list[Permissions]
    buildings: Buildings

    def to_bytes(self) -> bytes:
        return pack_gf_container(
            (self.model, *(perms.to_bytes() for perms in self.permissions), self.buildings.to_bytes()),
            self.signature
        )

    @classmethod
    def from_bytes(cls, data: bytes | bytearray):
        files, signature = unpack_gf_container(data)
        return cls(
            signature,
            files[0],
            [Permissions.from_bytes(f, signature) for f in files[1:-1]],
            Buildings.from_bytes(files[-1]),
        )


@dataclass
class BuildingsBundleResource:
    # Only make those thing editable that are necessary
    res_id: int
    type: int
    door_id: int
    # door_x: int
    # door_y: int
    # door_z: int
    # unk1: int
    # anim_type: int
    # unk2: int
    # anim_entry_count: int
    # anim_count: int
    # offsets: list[int]
    # animations: list[bytes]
    other: bytes

    def to_bytes(self) -> bytes:
        return write_bytes((
            (self.res_id, 2, True),
            (self.type, 2, False),
            (self.door_id, 2, True),
        )) + self.other
        # return write_bytes((
        #     (self.res_id, 2, True),
        #     (self.type, 2, False),
        #     (self.door_id, 2, True),
        #     (self.door_x, 2, True),
        #     (self.door_y, 2, True),
        #     (self.door_z, 2, True),
        #     (self.unk1, 2, True),
        #     (0, 2, True),
        #     (self.anim_type, 1, True),
        #     (self.unk2, 1, True),
        #     (self.anim_entry_count, 1, True),
        #     (self.anim_count, 1, True),
        #     (self.offsets[0], 4, True),
        #     (self.offsets[1], 4, True),
        #     (self.offsets[2], 4, True),
        #     (self.offsets[3], 4, True),
        # )) + b''.join(self.animations)

    @classmethod
    def from_bytes(cls, data: bytes | bytearray):
        return cls(
            read_short(data, 0, True),
            read_short(data, 2, False),
            read_short(data, 4, True),
            data[6:],
        )
        # offsets = [read_int(data, 20, True), read_int(data, 21, True), read_int(data, 22, True), read_int(data, 23, True)]
        # return cls(
        #     read_short(data, 0, True),
        #     read_short(data, 2, False),
        #     read_short(data, 4, True),
        #     read_short(data, 6, True),
        #     read_short(data, 8, True),
        #     read_short(data, 10, True),
        #     read_short(data, 12, True),
        #     data[16],
        #     data[17],
        #     data[18],
        #     data[19],
        #     offsets,
        #     [data[16 + off:16 + off + read_int(data, 24 + off, True)] if off != -1 else b'' for off in offsets],
        # )


@dataclass
class BuildingsBundle:
    signature: bytes
    resources: list[BuildingsBundleResource]
    models: list[bytes]

    def __getitem__(self, key: int) -> tuple[BuildingsBundleResource, bytes]:
        """resource, model = self[uid]"""
        for i in range(len(self.resources)):
            if self.resources[i].res_id == key:
                return self.resources[i], self.models[i]
        raise KeyError(key)

    def __setitem__(self, key: int, value: tuple[BuildingsBundleResource, bytes]):
        """self[uid] = (resource, model)"""
        for i in range(len(self.resources)):
            if self.resources[i].res_id == key:
                self.resources[i] = value[0]
                self.models[i] = value[1]
                return
        assert len(self.resources) == len(self.models), \
            f"len(self.resources) == {len(self.resources)}, len(self.models) = {len(self.models)}"
        self.resources.append(value[0])
        self.models.append(value[1])

    def pop(self, key: int) -> tuple[BuildingsBundleResource, bytes]:
        for i in range(len(self.resources)):
            if self.resources[i].res_id == key:
                return self.resources.pop(i), self.models.pop(i)
        raise KeyError(key)

    def change_id(self, old_id: int, new_id: int):
        for i in range(len(self.resources)):
            if self.resources[i].res_id == old_id:
                self.resources[i].res_id = new_id
            if self.resources[i].door_id == old_id:
                self.resources[i].door_id = new_id

    @property
    def all_ids(self) -> tuple[int, ...]:
        return tuple(sorted(r.res_id for r in self.resources))

    @property
    def all_door_ids(self) -> tuple[int, ...]:
        return tuple(sorted(set(r.door_id for r in self.resources)))

    def to_bytes(self) -> bytes:
        return pack_gf_container(
            [r.to_bytes() for r in self.resources] + self.models,
            self.signature
        )

    @classmethod
    def from_bytes(cls, data: bytes | bytearray):
        files, signature = unpack_gf_container(data)
        return cls(
            signature,
            list(BuildingsBundleResource.from_bytes(f) for f in files[:len(files)//2]),
            list(files[len(files)//2:]),
        )


@dataclass
class Matrix:
    width: int
    height: int
    chunks: list[int]
    zones: list[int]

    def __setitem__(self, key: tuple[int, int], value: tuple[int, int]):
        index = key[1] * self.width + key[0]
        self.chunks[index], self.zones[index] = value

    def __getitem__(self, key: tuple[int, int]) -> tuple[int, int]:
        index = key[1] * self.width + key[0]
        return self.chunks[index], self.zones[index]

    def to_bytes(self) -> bytes:
        assert not self.zones or len(self.chunks) == len(self.zones), \
            f"{len(self.chunks)} chunks, but {len(self.zones)} zones"
        return (bool(self.zones).to_bytes(4, "little") +
                self.width.to_bytes(2, "little") + self.height.to_bytes(2, "little") +
                b''.join(chunk.to_bytes(4, "little", signed=True) for chunk in self.chunks) +
                b''.join(zone.to_bytes(4, "little", signed=True) for zone in self.zones))

    @classmethod
    def from_bytes(cls, data: bytes | bytearray):
        width = int.from_bytes(data[4:6], "little")
        height = int.from_bytes(data[6:8], "little")
        return cls(
            width,
            height,
            [int.from_bytes(data[8+i*4:12+i*4], "little", signed=True) for i in range(width * height)],
            [] if not bool(data[0]) else [int.from_bytes(data[8+i*4:12+i*4], "little", signed=True)
                                          for i in range(width * height, width * height * 2)],
        )

    def fill(self, chunk_id: int):
        for i in range(len(self.chunks)):
            if self.chunks[i] == -1:
                self.chunks[i] = chunk_id


@dataclass
class FurnitureEntity:
    script: int
    condition: int
    interact: int
    is_rail: bool

    rail_line: int
    rail_front: int
    rail_side: int
    x: int
    z: int
    y: int

    def to_bytes(self) -> bytes:
        start = (self.script + (self.condition << 16) +
                 (self.interact << 32) + (self.is_rail << 48)).to_bytes(8, "little")
        if self.is_rail:
            middle = ((self.rail_line + (self.rail_front << 16)).to_bytes(4, "little") +
                      self.rail_side.to_bytes(2, "little", signed=True) + b'\0\0')
        else:
            middle = self.x.to_bytes(4, "little", signed=True) + self.z.to_bytes(4, "little", signed=True)
        return start + middle + self.y.to_bytes(4, "little", signed=True)

    @classmethod
    def from_bytes(cls, data: bytes | bytearray, offset=0):
        is_rail = data[offset+6:offset+8] != b'\0\0'
        if is_rail:
            coords = (
                int.from_bytes(data[offset+8:offset+10], "little"),
                int.from_bytes(data[offset+10:offset+12], "little"),
                int.from_bytes(data[offset+12:offset+14], "little", signed=True),
                0, 0,
            )
        else:
            coords = (
                0, 0, 0,
                int.from_bytes(data[offset+8:offset+12], "little", signed=True),
                int.from_bytes(data[offset+12:offset+16], "little", signed=True),
            )
        return cls(
            int.from_bytes(data[offset+0:offset+2], "little"),
            int.from_bytes(data[offset+2:offset+4], "little"),
            int.from_bytes(data[offset+4:offset+6], "little"),
            is_rail,
            *coords,
            int.from_bytes(data[offset+16:offset+20], "little", signed=True),
        )


@dataclass
class NPCEntity:
    id: int
    obj_code: int
    move: int
    event_type: int
    flag: int
    script: int
    direction: int
    params: tuple[int, int, int]
    width: int
    height: int
    is_rail: bool
    rail_line: int
    rail_front: int
    rail_side: int
    x: int
    z: int
    y: bytes | float

    def to_bytes(self) -> bytes:
        if isinstance(self.y, float):
            self.y = int(self.y * 4096).to_bytes(4, signed=True)
        if self.is_rail:
            coords = write_bytes((
                (self.rail_line, 2, False),
                (self.rail_front, 2, False),
                (self.rail_side, 2, True),
                (0, 2, False),
            ))
        else:
            coords = write_bytes((
                (self.x, 2, False),
                (self.z, 2, False),
            )) + self.y
        return write_bytes((
            (self.id, 2, False),
            (self.obj_code, 2, False),
            (self.move, 2, False),
            (self.event_type, 2, False),
            (self.flag, 2, False),
            (self.script, 2, False),
            (self.direction, 2, False),
            (self.params[0], 2, False),
            (self.params[1], 2, False),
            (self.params[2], 2, False),
            (self.width, 2, True),
            (self.height, 2, True),
            (self.is_rail, 4, True),
        )) + coords

    @classmethod
    def from_bytes(cls, data: bytes | bytearray, offset=0):
        is_rail = data[offset+24:offset+28] != b'\0\0\0\0'
        if is_rail:
            late = (
                int.from_bytes(data[offset + 28:offset + 30], "little"),
                int.from_bytes(data[offset + 30:offset + 32], "little"),
                int.from_bytes(data[offset + 32:offset + 34], "little", signed=True),
                0, 0, b'',
            )
        else:
            late = (
                0, 0, 0,
                int.from_bytes(data[offset + 28:offset + 30], "little"),
                int.from_bytes(data[offset + 30:offset + 32], "little"),
                data[offset + 32:offset + 36],
            )
        return cls(
            read_short(data, offset+0),
            read_short(data, offset+2),
            read_short(data, offset+4),
            read_short(data, offset+6),
            read_short(data, offset+8),
            read_short(data, offset+10),
            read_short(data, offset+12),
            (
                read_short(data, offset+14),
                read_short(data, offset+16),
                read_short(data, offset+18),
            ),
            read_short(data, offset+20),
            read_short(data, offset+22),
            is_rail,
            *late,
        )


@dataclass
class WarpEntity:
    zone: int
    warp: int
    direction: int
    transition: int
    is_rail: bool
    rail_line: int
    rail_front: int
    rail_side: int
    x: int
    y: int
    z: int
    width: int
    height: int
    unknown: int

    def to_bytes(self) -> bytes:
        if self.is_rail:
            coords = write_bytes((
                (self.rail_line, 2, False),
                (self.rail_front, 2, False),
                (self.rail_side, 2, True),
            ))
        else:
            coords = write_bytes((
                (self.x, 2, True),
                (self.y, 2, True),
                (self.z, 2, True),
            ))
        return write_bytes((
            (self.zone, 2, False),
            (self.warp, 2, False),
            (self.direction, 1, False),
            (self.transition, 1, False),
            (self.is_rail, 2, False),
        )) + coords + write_bytes((
            (self.width, 2, True),
            (self.height, 2, True),
            (self.unknown, 2, False),
        ))

    @classmethod
    def from_bytes(cls, data: bytes | bytearray, offset=0):
        is_rail = data[offset+6:offset+8] == b'\1\0'
        if is_rail:
            coords = (
                read_short(data, offset + 8),
                read_short(data, offset + 10),
                read_short(data, offset + 12, True),
                0, 0, 0,
            )
        else:
            coords = (
                0, 0, 0,
                read_short(data, offset + 8, True),
                read_short(data, offset + 10, True),
                read_short(data, offset + 12, True),
            )
        return cls(
            read_short(data, offset+0),
            read_short(data, offset+2),
            data[offset+4],
            data[offset+5],
            is_rail,
            *coords,
            read_short(data, offset+14, True),
            read_short(data, offset+16, True),
            read_short(data, offset+18),
        )

    def copy(self) -> Self:
        return WarpEntity(**{key: self.__dict__[key] for key in self.__annotations__})


@dataclass
class TriggerEntity:
    script: int
    value: int
    var: int
    type: int
    is_rail: bool
    rail_line: int
    rail_front: int
    rail_side: int
    x: int
    z: int
    width: int
    height: int
    y: int
    unknown: int

    def to_bytes(self) -> bytes:
        if self.is_rail:
            coords = write_bytes((
                (self.rail_line, 2, False),
                (self.rail_front, 2, False),
                (self.rail_side, 2, True),
                (self.width, 2, False),
                (self.height, 2, False),
            ))
        else:
            coords = write_bytes((
                (self.x, 2, True),
                (self.z, 2, True),
                (self.width, 2, False),
                (self.height, 2, False),
                (self.y, 2, True),
            ))
        return write_bytes((
            (self.script, 2, False),
            (self.value, 2, False),
            (self.var, 2, False),
            (self.type, 2, False),
            (self.is_rail, 2, False),
        )) + coords + write_bytes((
            (self.unknown, 2, True),
        ))

    @classmethod
    def from_bytes(cls, data: bytes | bytearray, offset=0):
        is_rail = data[offset+8:offset+10] != b'\0\0'
        if is_rail:
            coords = (
                read_short(data, offset + 10),
                read_short(data, offset + 12),
                read_short(data, offset + 14, True),
                0, 0,
                read_short(data, offset + 16),
                read_short(data, offset + 18),
                0,
            )
        else:
            coords = (
                0, 0, 0,
                read_short(data, offset + 10, True),
                read_short(data, offset + 12, True),
                read_short(data, offset + 14),
                read_short(data, offset + 16),
                read_short(data, offset + 18, True),

            )
        return cls(
            read_short(data, offset+0),
            read_short(data, offset+2),
            read_short(data, offset+4),
            read_short(data, offset+6),
            is_rail,
            *coords,
            read_short(data, offset+20, True),
        )


@dataclass
class Entities:
    furnitures: list[FurnitureEntity]
    npcs: list[NPCEntity]
    warps: list[WarpEntity]
    triggers: list[TriggerEntity]
    init_script: bytes  # Very complicated, maybe later

    def to_bytes(self) -> bytes:
        return write_bytes((
            (4 + len(self.furnitures)*20 + len(self.npcs)*36 + len(self.warps)*20 + len(self.triggers)*22, 4, True),
            (len(self.furnitures), 1, False),
            (len(self.npcs), 1, False),
            (len(self.warps), 1, False),
            (len(self.triggers), 1, False),
        )) + b''.join(
            f.to_bytes() for f in self.furnitures
        ) + b''.join(
            n.to_bytes() for n in self.npcs
        ) + b''.join(
            w.to_bytes() for w in self.warps
        ) + b''.join(
            t.to_bytes() for t in self.triggers
        ) + self.init_script

    @classmethod
    def from_bytes(cls, data: bytes | bytearray):
        # length = int.from_bytes(data[0:4], "little")
        fcount = data[4]
        ncount = data[5]
        wcount = data[6]
        tcount = data[7]
        return cls(
            [FurnitureEntity.from_bytes(data, 8 + i*20) for i in range(fcount)],
            [NPCEntity.from_bytes(data, 8 + fcount*20 + i*36) for i in range(ncount)],
            [WarpEntity.from_bytes(data, 8 + fcount*20 + ncount*36 + i*20) for i in range(wcount)],
            [TriggerEntity.from_bytes(data, 8 + fcount*20 + ncount*36 + wcount*20 + i*22) for i in range(tcount)],
            data[8 + fcount*20 + ncount*36 + wcount*20 + tcount*22:],
        )
