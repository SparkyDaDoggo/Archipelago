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
