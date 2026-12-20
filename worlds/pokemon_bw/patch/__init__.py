from dataclasses import dataclass


def read_short(data: bytes | bytearray, offset=0, signed=False) -> int:
    return int.from_bytes(data[offset:offset+2], "little", signed=signed)


def read_int(data: bytes | bytearray, offset=0, signed=False) -> int:
    return int.from_bytes(data[offset:offset+4], "little", signed=signed)


def write_bytes(values: tuple[tuple[int, int, bool], ...]) -> bytes:
    return b''.join(num.to_bytes(count, "little", signed=signed) for num, count, signed in values)


@dataclass
class Trade:
    id: int  # 0x0
    offer: int  # 0x4
    form: int  # 0x8
    level: int  # 0xc
    ivs: tuple[int, int, int, int, int, int]  # 0x10-24
    unks_28: tuple[int, int]  # 0x28-2c
    gender: int  # 0x30
    ot: int  # 0x34
    unks_38: tuple[int, int, int, int, int]  # 0x38-48
    item: int  # 0x4c
    unks_50: tuple[int, int, int]  # 0x50-58
    request: int  # 0x5c
    request_gender: int  # 0x60
    unks_64: tuple[int, int]  # 0x64-68

    def to_bytes(self) -> bytes:
        return write_bytes((
            (self.id, 4, False),
            (self.offer, 4, False),
            (self.form, 4, False),
            (self.level, 4, False),
            (self.ivs[0], 4, False),
            (self.ivs[1], 4, False),
            (self.ivs[2], 4, False),
            (self.ivs[3], 4, False),
            (self.ivs[4], 4, False),
            (self.ivs[5], 4, False),
            (self.unks_28[0], 4, False),
            (self.unks_28[1], 4, False),
            (self.gender, 4, False),
            (self.ot, 4, False),
            (self.unks_38[0], 4, False),
            (self.unks_38[1], 4, False),
            (self.unks_38[2], 4, False),
            (self.unks_38[3], 4, False),
            (self.unks_38[4], 4, False),
            (self.item, 4, False),
            (self.unks_50[0], 4, False),
            (self.unks_50[1], 4, False),
            (self.unks_50[2], 4, False),
            (self.request, 4, False),
            (self.request_gender, 4, False),
            (self.unks_64[0], 4, False),
            (self.unks_64[1], 4, False),
        ))

    @classmethod
    def from_bytes(cls, data: bytes | bytearray):
        return cls(
            read_int(data, 0),
            read_int(data, 4),
            read_int(data, 8),
            read_int(data, 12),
            (read_int(data, 0x10), read_int(data, 0x14), read_int(data, 0x18),
             read_int(data, 0x1c), read_int(data, 0x20), read_int(data, 0x24), ),
            (read_int(data, 0x28), read_int(data, 0x2c), ),
            read_int(data, 0x30),
            read_int(data, 0x34),
            (read_int(data, 0x38), read_int(data, 0x3c), read_int(data, 0x40),
             read_int(data, 0x44), read_int(data, 0x48), ),
            read_int(data, 0x4c),
            (read_int(data, 0x50), read_int(data, 0x54), read_int(data, 0x58), ),
            read_int(data, 0x5c),
            read_int(data, 0x60),
            (read_int(data, 0x64), read_int(data, 0x68), ),
        )


@dataclass
class EncounterSeason:
    chances: tuple[int, int, bool, int, bool, int, bool]
    unk: int
    grass: list[tuple[int, int, int, int]]  # [(dex number, form, min level, max level)]
    dark_grass: list[tuple[int, int, int, int]]
    rustling_grass: list[tuple[int, int, int, int]]
    surfing: list[tuple[int, int, int, int]]
    surfing_rippling: list[tuple[int, int, int, int]]
    fishing: list[tuple[int, int, int, int]]
    fishing_rippling: list[tuple[int, int, int, int]]

    def to_bytes(self) -> bytes:
        assert len(self.grass) == len(self.dark_grass) == len(self.rustling_grass) == 12, \
            f"{len(self.grass)} {len(self.dark_grass)} {len(self.rustling_grass)}"
        assert len(self.surfing) == len(self.surfing_rippling) == len(self.fishing) == len(self.fishing_rippling) == 5, \
            f"{len(self.surfing)} {len(self.surfing_rippling)} {len(self.fishing)} {len(self.fishing_rippling)}"
        return bytes(self.chances) + bytes((self.unk, )) + b''.join(
            bytes((dex % 256, dex // 256 + (form << 3), minlvl, maxlvl))
            for dex, form, minlvl, maxlvl in self.grass
        ) + b''.join(
            bytes((dex % 256, dex // 256 + (form << 3), minlvl, maxlvl))
            for dex, form, minlvl, maxlvl in self.dark_grass
        ) + b''.join(
            bytes((dex % 256, dex // 256 + (form << 3), minlvl, maxlvl))
            for dex, form, minlvl, maxlvl in self.rustling_grass
        ) + b''.join(
            bytes((dex % 256, dex // 256 + (form << 3), minlvl, maxlvl))
            for dex, form, minlvl, maxlvl in self.surfing
        ) + b''.join(
            bytes((dex % 256, dex // 256 + (form << 3), minlvl, maxlvl))
            for dex, form, minlvl, maxlvl in self.surfing_rippling
        ) + b''.join(
            bytes((dex % 256, dex // 256 + (form << 3), minlvl, maxlvl))
            for dex, form, minlvl, maxlvl in self.fishing
        ) + b''.join(
            bytes((dex % 256, dex // 256 + (form << 3), minlvl, maxlvl))
            for dex, form, minlvl, maxlvl in self.fishing_rippling
        )

    @classmethod
    def from_bytes(cls, data: bytes | bytearray):
        grass = [(data[8+i*4] + (data[8+i*4+1] % 8 << 8), data[8+i*4+1] >> 3, data[8+i*4+2], data[8+i*4+3])
                 for i in range(0, 12)]
        dark_grass = [(data[8+i*4] + (data[8+i*4+1] % 8 << 8), data[8+i*4+1] >> 3, data[8+i*4+2], data[8+i*4+3])
                      for i in range(12, 24)]
        rustling_grass = [(data[8+i*4] + (data[8+i*4+1] % 8 << 8), data[8+i*4+1] >> 3, data[8+i*4+2], data[8+i*4+3])
                          for i in range(24, 36)]
        surfing = [(data[8+i*4] + (data[8+i*4+1] % 8 << 8), data[8+i*4+1] >> 3, data[8+i*4+2], data[8+i*4+3])
                   for i in range(36, 41)]
        surfing_rippling = [(data[8+i*4] + (data[8+i*4+1] % 8 << 8), data[8+i*4+1] >> 3, data[8+i*4+2], data[8+i*4+3])
                            for i in range(41, 46)]
        fishing = [(data[8+i*4] + (data[8+i*4+1] % 8 << 8), data[8+i*4+1] >> 3, data[8+i*4+2], data[8+i*4+3])
                   for i in range(46, 51)]
        fishing_rippling = [(data[8+i*4] + (data[8+i*4+1] % 8 << 8), data[8+i*4+1] >> 3, data[8+i*4+2], data[8+i*4+3])
                            for i in range(51, 56)]
        return cls(
            (data[0], data[1], bool(data[2]), data[3], bool(data[4]), data[5], bool(data[6]), ),
            data[7],
            grass,
            dark_grass,
            rustling_grass,
            surfing,
            surfing_rippling,
            fishing,
            fishing_rippling,
        )


@dataclass
class EncounterTable:
    seasons: list[EncounterSeason]

    def to_bytes(self) -> bytes:
        assert len(self.seasons) in (1, 4), f"{len(self.seasons)}"
        return b''.join(season.to_bytes() for season in self.seasons)

    @classmethod
    def from_bytes(cls, data: bytes | bytearray):
        return cls(
            [EncounterSeason.from_bytes(data[i*232:(i+1)*232]) for i in range(len(data) // 232)]
        )
