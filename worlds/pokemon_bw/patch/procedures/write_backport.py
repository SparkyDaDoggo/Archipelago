import os
from typing import TYPE_CHECKING

import Utils
from settings import get_settings
from ..maps.map_insert import MapPorter
from ..maps.data import Matrix, Container, NPCEntity, Entities
from ...ndspy.rom import NintendoDSRom

if TYPE_CHECKING:
    from ...rom import PokemonBWPatch


def get_bw2_rom_bytes() -> bytes:
    file_name = get_bw2_rom_path()
    with open(file_name, "rb") as file:
        base_rom_bytes = bytes(file.read())
    return base_rom_bytes


def get_bw2_rom_path() -> str:
    file_name = get_settings()["pokemon_bw_settings"][f"bw2_rom"]
    if not os.path.exists(file_name):
        file_name = Utils.user_path(file_name)
    return file_name


def patch(rom: NintendoDSRom, world_package: str, bw_patch_instance: "PokemonBWPatch",
          files_dump: dict[str, bytes | bytearray]) -> None:
    # TODO add files dump tp map porter
    from ...data.backport.maps import map_ports
    from ...data.backport.chunks import chunk_ports
    from ...data.backport.fixes import perms_fixes, warp_fixes, new_npc

    porter = MapPorter(rom, NintendoDSRom(get_bw2_rom_bytes()))

    for m_port in map_ports:
        porter.port_zone(m_port.source_id, dest_zone_id=m_port.dest_id, bgm=m_port.bgm, port_matrix=m_port.port_matrix,
                         parent=m_port.parent_zone, dest_encounter_id=m_port.encounter_id,
                         include_map_replace=m_port.include_map_replace, dest_text_id=m_port.text_id)
    matrix_packs = {}
    for c_port in chunk_ports:
        key = (c_port.source_matrix, c_port.dest_matrix if c_port.dest_matrix != -1 else c_port.source_matrix,
               c_port.include_map_replace)
        entries = (
            ((coord[0], coord[1], coord[0], coord[1], c_port.zone_id) if len(coord) == 2 else (*coord, c_port.zone_id))
            for coord in c_port.coords
        )
        if key not in matrix_packs:
            matrix_packs[key] = []
        matrix_packs[key].extend(entries)
    for (source, dest, replace), entries in matrix_packs.items():
        porter.port_matrix_entries(source, dest, replace, entries)
    for warp in warp_fixes:
        porter.connect_warps(*(warp[0]), *(warp[1]))
    for perm_fix in perms_fixes:
        if isinstance(perm_fix.chunk, tuple):
            matrix_id = porter.zones_dest[perm_fix.chunk[0]].matrix if perm_fix.chunk[1] else perm_fix.chunk[0]
            if matrix_id not in porter.matrices_obj_dest:
                porter.matrices_obj_dest[matrix_id] = Matrix.from_bytes(porter.matrices_dest.files[matrix_id])
            matrix = porter.matrices_obj_dest[matrix_id]
            chunk_id = matrix.chunks[perm_fix.chunk[3] * matrix.width + perm_fix.chunk[2]]
        else:
            chunk_id = perm_fix.chunk
        if chunk_id not in porter.containers_obj_dest:
            porter.containers_obj_dest[chunk_id] = Container.from_bytes(porter.containers_dest.files[chunk_id])
        chunk_obj = porter.containers_obj_dest[chunk_id]
        width = chunk_obj.permissions[perm_fix.perms].width
        for tab in perm_fix.table:
            table = getattr(chunk_obj.permissions[perm_fix.perms], tab)
            value = perm_fix.value_source
            if isinstance(value, tuple):
                value = table[value[1] * width + value[0]]
            for dest_range in perm_fix.dest:
                if len(dest_range) == 2:
                    table[dest_range[1] * width + dest_range[0]] = value
                else:
                    for y in range(dest_range[1], dest_range[3] + 1):
                        for x in range(dest_range[0], dest_range[2] + 1):
                            table[y * width + x] = value
    for npc in new_npc:
        entities_id = porter.zones_dest[npc.zone].entities
        if entities_id not in porter.entities_obj_dest:
            porter.entities_obj_dest[entities_id] = Entities.from_bytes(porter.entities_files_dest.files[entities_id])
        entities = porter.entities_obj_dest[entities_id]
        entity = NPCEntity(len(entities.npcs), 000000000, 0, 0, npc.flag, npc.script, npc.direction,
                           (0, 0, 0), 0, 0, False, 0, 0, 0, npc.x, npc.z, float(npc.y))
        entities.npcs.append(entity)

    porter.write(files_dump)
