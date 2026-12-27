from typing import TYPE_CHECKING

import orjson

from ...ndspy.rom import NintendoDSRom
from ...ndspy.narc import NARC
from ..maps.data import Entities

if TYPE_CHECKING:
    from ...rom import PokemonBWPatch


def patch(rom: NintendoDSRom, world_package: str, bw_patch_instance: "PokemonBWPatch",
          files_dump: dict[str, bytes | bytearray]) -> None:

    narc = NARC(rom.getFileByName("a/1/2/5"))
    opt = orjson.loads(bw_patch_instance.files.get("slot_data.json", b'{}'))["options"]
    multiplier = 100 - opt["decrease_trainer_eyesight"]

    for i in range(len(narc.files)):
        entities = Entities.from_bytes(narc.files[i])
        for npc in entities.npcs:
            if npc.script in range(3000, 7000):
                npc.params = (npc.params[0] * multiplier // 100, *npc.params[1:])
        files_dump[f"a125/{i}"] = narc.files[i] = entities.to_bytes()

    rom.setFileByName("a/1/2/5", narc.save())
