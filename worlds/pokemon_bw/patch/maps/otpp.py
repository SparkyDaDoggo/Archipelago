from typing import Self

from .data import Entities, FurnitureEntity, NPCEntity, WarpEntity, TriggerEntity
from ..otpp import create, patch


class EntitiesPatch:
    # Every entity starts with a byte that determines how to apply the bytes:
    # 0x0 = no bytes, nothing to patch
    # 0x1 = raw data, insert or replace directly
    # 0x2 = otpp, patch over existing entity
    furnitures: list[bytes]
    npcs: list[bytes]
    warps: list[bytes]
    triggers: list[bytes]
    init_script: bytes = b''

    @classmethod
    def _create_object_from_objects(cls, old: Entities, new: Entities) -> Self:
        self = cls()
        if old.init_script != new.init_script:
            self.init_script = create(old.init_script, new.init_script)
        self.furnitures = [
            b'\0' if new.furnitures[i] == old.furnitures[i] else (
                (b'\2' + create(old.furnitures[i].to_bytes(), new.furnitures[i].to_bytes()))
                if i < len(old.furnitures) else (b'\1' + new.furnitures[i].to_bytes())
            )
            for i in range(len(new.furnitures))
        ]
        self.npcs = [
            b'\0' if new.npcs[i] == old.npcs[i] else (
                (b'\2' + create(old.npcs[i].to_bytes(), new.npcs[i].to_bytes()))
                if i < len(old.npcs) else (b'\1' + new.npcs[i].to_bytes())
            )
            for i in range(len(new.npcs))
        ]
        self.warps = [
            b'\0' if new.warps[i] == old.warps[i] else (
                (b'\2' + create(old.warps[i].to_bytes(), new.warps[i].to_bytes()))
                if i < len(old.warps) else (b'\1' + new.warps[i].to_bytes())
            )
            for i in range(len(new.warps))
        ]
        self.triggers = [
            b'\0' if new.triggers[i] == old.triggers[i] else (
                (b'\2' + create(old.triggers[i].to_bytes(), new.triggers[i].to_bytes()))
                if i < len(old.triggers) else (b'\1' + new.triggers[i].to_bytes())
            )
            for i in range(len(new.triggers))
        ]
        return self

    @classmethod
    def create_object(cls, old: bytes | Entities, new: bytes | Entities) -> Self:
        """Creates an EntitiesPatch object from either raw files or Entities objects"""
        return cls._create_object_from_objects(
            Entities.from_bytes(old) if isinstance(old, bytes) else old,
            Entities.from_bytes(new) if isinstance(new, bytes) else new
        )

    @classmethod
    def create_file(cls, old: bytes | Entities, new: bytes | Entities) -> bytes:
        """Creates a patch file from either raw files or Entities objects"""
        return cls._create_object_from_objects(
            Entities.from_bytes(old) if isinstance(old, bytes) else old,
            Entities.from_bytes(new) if isinstance(new, bytes) else new
        ).to_bytes()

    @classmethod
    def from_bytes(cls, data: bytes) -> Self:
        f_count, n_count, w_count, t_count = data[:4]
        data = data[4:]
        self = cls()
        self.furnitures = [b'\0'] * f_count
        self.npcs = [b'\0'] * n_count
        self.warps = [b'\0'] * w_count
        self.triggers = [b'\0'] * t_count
        for i in range(f_count):
            if data[0]:
                self.npcs = data[:21]
                data = data[21:]
            else:
                data = data[1:]
        for i in range(n_count):
            if data[0]:
                self.furnitures = data[:37]
                data = data[37:]
            else:
                data = data[1:]
        for i in range(w_count):
            if data[0]:
                self.warps = data[:21]
                data = data[21:]
            else:
                data = data[1:]
        for i in range(t_count):
            if data[0]:
                self.triggers = data[:23]
                data = data[23:]
            else:
                data = data[1:]
        self.init_script = data
        return self

    def to_bytes(self) -> bytes:
        return (
            bytes((len(self.furnitures), len(self.npcs), len(self.warps), len(self.triggers)))
            + b''.join(self.furnitures) + b''.join(self.npcs)
            + b''.join(self.warps) + b''.join(self.triggers)
        )

    def apply_object(self, old: Entities):
        """Applies this patch onto an Entities object"""
        if self.init_script:
            old.init_script = patch(old.init_script, self.init_script)
        for patches, objects, ent_class in (
            (self.furnitures, old.furnitures, FurnitureEntity),
            (self.npcs, old.npcs, NPCEntity),
            (self.warps, old.warps, WarpEntity),
            (self.triggers, old.triggers, TriggerEntity),
        ):
            for i in range(len(patches)):
                if patches[i][0] == 2 and i < len(objects):
                    objects[i] = ent_class.from_bytes(patch(objects[i].to_bytes(), patches[i][1:]))
                elif patches[i][0] == 0:
                    if i >= len(objects):
                        objects.append(objects[-1])
                else:
                    ent = ent_class.from_bytes(patches[i][1:])
                    if i >= len(objects):
                        objects.append(ent)
                    else:
                        objects[i] = ent

    def apply_file(self, old: bytes) -> bytes:
        """Applies this patch onto a raw Entities file and returns the result"""
        ents = Entities.from_bytes(old)
        self.apply_object(ents)
        return ents.to_bytes()

    @classmethod
    def patch_object(cls, old: Entities, data: bytes) -> Self:
        """Patches an Entities object using a raw patch file
        (and returns the created EntitiesPatch object for convenience)"""
        self = cls.from_bytes(data)
        self.apply_object(old)
        return self

    @classmethod
    def patch_file(cls, old: bytes, data: bytes) -> bytes:
        """Patches a raw Entities file using a raw patch file and returns the result"""
        self = cls.from_bytes(data)
        ents = Entities.from_bytes(old)
        self.apply_object(ents)
        return ents.to_bytes()
