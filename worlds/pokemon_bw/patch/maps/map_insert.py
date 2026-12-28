from typing import TYPE_CHECKING, Iterable, Literal
from dataclasses import dataclass

from ...ndspy.narc import NARC
from ...ndspy import codeCompression
from .data import Zone, Area, Container, Entities, Matrix, MapReplace, BuildingsBundle
from .distances import bw2_to_bw, inclinations_translate
from .permissions import behavior_fix
from ..text import decode, encode

if TYPE_CHECKING:
    from ...ndspy.rom import NintendoDSRom


@dataclass
class Cache:
    zone: dict[int, int]
    area: dict[int, int]
    container: dict[int, int]
    matrix: dict[int, int]
    text: dict[int, int]
    encounter: dict[int, int]
    matrix_cam_boundaries: dict[int, int]
    camera: dict[int, int]
    building_ext: dict[int, int]
    building_int: dict[int, int]
    textures: dict[int, int]
    animations: dict[int, int]
    frames: dict[int, int]
    lights: dict[int, int]


class MapPorter:

    def __init__(self, dest: "NintendoDSRom", source: "NintendoDSRom", debug=False):
        """Assumes that source is a BW2 ROM (english or german) and dest is an english BW ROM"""
        self.debug = debug
        self.log("Initializing MapPorter instance...")
        self.dest = dest
        self.source = source
        self.zones_narc_dest = NARC(dest.getFileByName("a/0/1/2"))
        zones_source = NARC(source.getFileByName("a/0/1/2")).files[0]
        self.zones_source = [Zone.from_bytes(zones_source, i)
                             for i in range(len(zones_source) // 48)]
        self.zones_dest = [Zone.from_bytes(self.zones_narc_dest.files[0], i)
                           for i in range(len(self.zones_narc_dest.files[0]) // 48)]
        areas_source = source.getFileByName("a/0/1/3")
        areas_dest = dest.getFileByName("a/0/1/3")
        self.areas_source = [Area.from_bytes(areas_source, i) for i in range(len(areas_source) // 10)]
        self.areas_dest = [Area.from_bytes(areas_dest, i) for i in range(len(areas_dest) // 10)]
        self.containers_source = NARC(source.getFileByName("a/0/0/8"))
        self.containers_dest = NARC(dest.getFileByName("a/0/0/8"))
        self.containers_obj_dest: dict[int, Container] = {}
        self.matrices_source = NARC(source.getFileByName("a/0/0/9"))
        self.matrices_dest = NARC(dest.getFileByName("a/0/0/9"))
        self.matrices_obj_dest: dict[int, Matrix] = {}
        self.mapreplace_narc_dest = NARC(dest.getFileByName("a/0/1/0"))
        mapreplace_source = NARC(source.getFileByName("a/0/1/0")).files[0]
        self.mapreplace_source = [MapReplace.from_bytes(mapreplace_source, i)
                                  for i in range(len(mapreplace_source) // 16)]
        self.mapreplace_dest = [MapReplace.from_bytes(self.mapreplace_narc_dest.files[0], i)
                                for i in range(len(self.mapreplace_narc_dest.files[0]) // 16)]
        self.texts_source = NARC(source.getFileByName("a/0/0/3"))
        self.texts_dest = NARC(dest.getFileByName("a/0/0/3"))
        self.encounters_source = NARC(source.getFileByName("a/1/2/7"))
        self.encounters_dest = NARC(dest.getFileByName("a/1/2/6"))
        self.entities_files_source = NARC(source.getFileByName("a/1/2/6"))
        self.entities_files_dest = NARC(dest.getFileByName("a/1/2/5"))
        self.entities_obj_dest: dict[int, Entities] = {}
        self.cam_boundaries_source = NARC(source.getFileByName("a/1/0/9"))
        self.cam_boundaries_dest = NARC(dest.getFileByName("a/1/0/8"))
        self.cam_source = NARC(source.getFileByName("a/0/5/9"))
        self.cam_dest = NARC(dest.getFileByName("a/0/6/0"))
        self.building_text_ext_source = NARC(source.getFileByName("a/1/7/4"))
        self.building_text_ext_dest = NARC(dest.getFileByName("a/1/7/6"))
        self.building_text_int_source = NARC(source.getFileByName("a/1/7/5"))
        self.building_text_int_dest = NARC(dest.getFileByName("a/1/7/7"))
        self.building_bundle_ext_source = NARC(source.getFileByName("a/2/2/5"))
        self.building_bundle_ext_dest = NARC(dest.getFileByName("a/2/2/9"))
        self.building_bundle_int_source = NARC(source.getFileByName("a/2/2/6"))
        self.building_bundle_int_dest = NARC(dest.getFileByName("a/2/3/0"))
        self.building_bundle_ext_obj_dest: dict[int, BuildingsBundle] = {}
        self.building_bundle_int_obj_dest: dict[int, BuildingsBundle] = {}
        self.textures_source = NARC(source.getFileByName("a/0/1/4"))
        self.textures_dest = NARC(dest.getFileByName("a/0/1/4"))
        self.animations_source = NARC(source.getFileByName("a/0/6/8"))
        self.animations_dest = NARC(dest.getFileByName("a/0/6/9"))
        self.frames_source = NARC(source.getFileByName("a/0/6/9"))
        self.frames_dest = NARC(dest.getFileByName("a/0/7/0"))
        self.lights_source = NARC(source.getFileByName("a/0/6/0"))
        self.lights_dest = NARC(dest.getFileByName("a/0/6/1"))
        self.cache = Cache({}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {})
        self.log("MapPorter initialized")

    def log(self, *msg):
        if self.debug:
            print(*msg)

    def port_texts(self, old_id: int) -> int:
        if old_id not in self.cache.text:
            self.cache.text[old_id] = len(self.texts_dest.files)
            self.texts_dest.files.append(self.texts_source.files[old_id])
        return self.cache.text[old_id]

    def port_encounters(self, old_id: int, dest_id: int = -1) -> int:
        if old_id not in self.cache.encounter:
            new_id = len(self.encounters_dest.files) if dest_id == -1 else dest_id
            self.cache.encounter[old_id] = new_id
            while len(self.encounters_dest.files) <= new_id:
                # These are just bytes, so no problem with repeatedly copying
                self.encounters_dest.files.append(self.encounters_source.files[old_id])
        return self.cache.encounter[old_id]

    def port_cam_bounds(self, old_id: int) -> int:
        if old_id not in self.cache.matrix_cam_boundaries:
            self.cache.matrix_cam_boundaries[old_id] = len(self.cam_boundaries_dest.files)
            self.cam_boundaries_dest.files.append(self.cam_boundaries_source.files[old_id])
        return self.cache.matrix_cam_boundaries[old_id]

    def port_camera(self, old_id: int) -> int:
        if old_id not in self.cache.camera:
            self.cache.camera[old_id] = len(self.cam_dest.files)
            self.cam_dest.files.append(self.cam_source.files[old_id])
        return self.cache.camera[old_id]

    def port_textures(self, old_id: int) -> int:
        if old_id not in self.cache.textures:
            self.cache.textures[old_id] = len(self.textures_dest.files)
            self.textures_dest.files.append(self.textures_source.files[old_id])
        return self.cache.textures[old_id]

    def port_animations(self, old_id: int) -> int:
        if old_id not in self.cache.animations:
            self.cache.animations[old_id] = len(self.animations_dest.files)
            self.animations_dest.files.append(self.animations_source.files[old_id])
        return self.cache.animations[old_id]

    def port_frames(self, old_id: int) -> int:
        if old_id not in self.cache.frames:
            self.cache.frames[old_id] = len(self.frames_dest.files)
            self.frames_dest.files.append(self.frames_source.files[old_id])
        return self.cache.frames[old_id]

    def port_lights(self, old_id: int) -> int:
        if old_id not in self.cache.lights:
            self.cache.lights[old_id] = len(self.lights_dest.files)
            self.lights_dest.files.append(self.lights_source.files[old_id])
        return self.cache.lights[old_id]

    def port_matrix(self, old_id: int, include_map_replace: bool) -> tuple[Matrix, int]:
        if old_id not in self.cache.matrix:
            self.cache.matrix[old_id] = new_id = len(self.matrices_dest.files)
            self.matrices_dest.files.append(b'\0' * 8)
            matrix = Matrix.from_bytes(self.matrices_source.files[old_id])
            matrix.zones.clear()
            for i in range(len(matrix.chunks)):
                old_chunk_id = matrix.chunks[i]
                matrix.chunks[i] = self.port_chunk(matrix.chunks[i])[1]
                if include_map_replace:
                    for mapreplace in self.mapreplace_source:
                        if mapreplace.matrix == old_id and mapreplace.base_container == old_chunk_id:
                            newmapreplace = mapreplace.copy()
                            newmapreplace.matrix = new_id
                            newmapreplace.base_container = matrix.chunks[i]
                            if newmapreplace.container_1:
                                newmapreplace.container_1 = self.port_chunk(newmapreplace.container_1)[1]
                            if newmapreplace.container_2:
                                newmapreplace.container_2 = self.port_chunk(newmapreplace.container_2)[1]
                            if newmapreplace.container_3:
                                newmapreplace.container_3 = self.port_chunk(newmapreplace.container_3)[1]
                            if newmapreplace.container_4:
                                newmapreplace.container_4 = self.port_chunk(newmapreplace.container_4)[1]
                            self.mapreplace_dest.append(newmapreplace)
            self.matrices_obj_dest[new_id] = matrix
            return matrix, new_id
        return self.matrices_obj_dest[self.cache.matrix[old_id]], self.cache.matrix[old_id]

    def port_matrix_entries(self, source_matrix_id: int, dest_matrix_id: int, include_map_replace: bool,
                            coords: Iterable[tuple[int, int, int, int, int]]):
        source_matrix = Matrix.from_bytes(self.matrices_source.files[source_matrix_id])
        if dest_matrix_id not in self.matrices_obj_dest:
            self.matrices_obj_dest[dest_matrix_id] = Matrix.from_bytes(self.matrices_dest.files[dest_matrix_id])
        dest_matrix = self.matrices_obj_dest[dest_matrix_id]
        for source_x, source_y, dest_x, dest_y, dest_zone in coords:
            dest_coord = dest_y * dest_matrix.width + dest_x
            old_id = source_matrix.chunks[source_y * source_matrix.width + source_x]
            dest_matrix.chunks[dest_coord] = self.port_chunk(old_id)[1]
            if include_map_replace:
                for mapreplace in self.mapreplace_source:
                    if mapreplace.matrix == source_matrix_id and mapreplace.base_container == old_id:
                        newmapreplace = mapreplace.copy()
                        newmapreplace.matrix = dest_matrix_id
                        newmapreplace.base_container = dest_matrix.chunks[dest_coord]
                        if newmapreplace.container_1:
                            newmapreplace.container_1 = self.port_chunk(newmapreplace.container_1)[1]
                        if newmapreplace.container_2:
                            newmapreplace.container_2 = self.port_chunk(newmapreplace.container_2)[1]
                        if newmapreplace.container_3:
                            newmapreplace.container_3 = self.port_chunk(newmapreplace.container_3)[1]
                        if newmapreplace.container_4:
                            newmapreplace.container_4 = self.port_chunk(newmapreplace.container_4)[1]
                        self.mapreplace_dest.append(newmapreplace)
            if dest_matrix.zones and dest_zone != -1:
                dest_matrix.zones[dest_coord] = dest_zone

    def replace_matrix_entries(self, source_matrix_id: int, dest_matrix_id: int, include_map_replace: bool,
                               coords: Iterable[tuple[int, int, int, int, int]]):
        source_matrix = Matrix.from_bytes(self.matrices_source.files[source_matrix_id])
        if dest_matrix_id not in self.matrices_obj_dest:
            self.matrices_obj_dest[dest_matrix_id] = Matrix.from_bytes(self.matrices_dest.files[dest_matrix_id])
        dest_matrix = self.matrices_obj_dest[dest_matrix_id]
        for source_x, source_y, dest_x, dest_y, dest_zone in coords:
            dest_coord = dest_y * dest_matrix.width + dest_x
            old_id = source_matrix.chunks[source_y * source_matrix.width + source_x]
            self.replace_chunk(old_id, dest_matrix.chunks[dest_coord])
            if include_map_replace:
                for mapreplace in self.mapreplace_source:
                    if mapreplace.matrix == source_matrix_id and mapreplace.base_container == old_id:
                        newmapreplace = mapreplace.copy()
                        newmapreplace.matrix = dest_matrix_id
                        newmapreplace.base_container = dest_matrix.chunks[dest_coord]
                        if newmapreplace.container_1:
                            newmapreplace.container_1 = self.port_chunk(newmapreplace.container_1)[1]
                        if newmapreplace.container_2:
                            newmapreplace.container_2 = self.port_chunk(newmapreplace.container_2)[1]
                        if newmapreplace.container_3:
                            newmapreplace.container_3 = self.port_chunk(newmapreplace.container_3)[1]
                        if newmapreplace.container_4:
                            newmapreplace.container_4 = self.port_chunk(newmapreplace.container_4)[1]
                        self.mapreplace_dest.append(newmapreplace)
            if dest_matrix.zones and dest_zone != -1:
                dest_matrix.zones[dest_coord] = dest_zone

    @staticmethod
    def fix_inclination(incl_list: list[int], index: int):
        assert incl_list[index] // 4 < len(inclinations_translate), f"Missing inclination ID {incl_list[index]}"
        incl_list[index] = inclinations_translate[incl_list[index] // 4] * 4 + (incl_list[index] & 3)

    @staticmethod
    def fix_distance(dist_list: list[int], index: int):
        assert dist_list[index] < len(bw2_to_bw), f"Missing distance ID {dist_list[index]}"
        dist_list[index] = bw2_to_bw[dist_list[index]]

    @staticmethod
    def fix_dist_incl(dist_list: list[int], incl_list: list[int], index: int):
        assert dist_list[index] < len(bw2_to_bw), f"Missing distance ID {dist_list[index]}"
        dist_list[index] = bw2_to_bw[dist_list[index]]
        assert incl_list[index] // 4 < len(inclinations_translate), f"Missing inclination ID {incl_list[index]}"
        incl_list[index] = inclinations_translate[incl_list[index] // 4] * 4 + (incl_list[index] & 3)

    @staticmethod
    def fix_dist_incl_bhvr(dist_list: list[int], incl_list: list[int], bhvr_list: list[int], index: int):
        assert dist_list[index] < len(bw2_to_bw), f"Missing distance ID {dist_list[index]}"
        dist_list[index] = bw2_to_bw[dist_list[index]]
        assert incl_list[index] // 4 < len(inclinations_translate), f"Missing inclination ID {incl_list[index]}"
        incl_list[index] = inclinations_translate[incl_list[index] // 4] * 4 + (incl_list[index] & 3)
        bhvr_list[index] = behavior_fix.get(bhvr_list[index], bhvr_list[index])

    def port_chunk(self, old_id: int) -> tuple[Container, int]:
        if old_id not in self.cache.container:
            self.cache.container[old_id] = new_id = len(self.containers_dest.files)
            self.containers_dest.files.append(b'')
            container = Container.from_bytes(self.containers_source.files[old_id])
            for perms in container.permissions:
                for i in range(len(perms.distances)):
                    self.fix_dist_incl_bhvr(perms.distances, perms.inclinations, perms.behaviors, i)
                for i in range(len(perms.corner_top_incs)):
                    self.fix_dist_incl(perms.corner_top_dists, perms.corner_top_incs, i)
                    self.fix_dist_incl(perms.corner_bottom_dists, perms.corner_bottom_incs, i)
            self.containers_obj_dest[new_id] = container
            return container, new_id
        return self.containers_obj_dest[self.cache.container[old_id]], self.cache.container[old_id]

    def replace_chunk(self, source_id: int, dest_id: int) -> Container:
        container = Container.from_bytes(self.containers_source.files[source_id])
        for perms in container.permissions:
            for i in range(len(perms.distances)):
                    self.fix_dist_incl_bhvr(perms.distances, perms.inclinations, perms.behaviors, i)
            for i in range(len(perms.corner_top_incs)):
                self.fix_dist_incl(perms.corner_top_dists, perms.corner_top_incs, i)
                self.fix_dist_incl(perms.corner_bottom_dists, perms.corner_bottom_incs, i)
        self.containers_obj_dest[dest_id] = container
        return container

    def port_buildings(self, old_id: int, new_area_id: int, is_exterior: bool) -> int:
        if is_exterior:
            if old_id in self.cache.building_ext:
                return self.cache.building_ext[old_id]
            self.cache.building_ext[old_id] = new_id = (new_area_id - 210) if new_area_id >= 210 else ((new_area_id - 2) // 4)
            self.building_text_ext_dest.files.extend((b'', ) * (new_id - len(self.building_text_ext_dest.files) + 1))  # + 4
            self.building_bundle_ext_dest.files.extend((b'', ) * (new_id - len(self.building_bundle_ext_dest.files) + 1))  # + 4
            bb_ext_obj = BuildingsBundle.from_bytes(self.building_bundle_ext_source.files[old_id])
            for i in range(1):  # range(4)
                self.building_bundle_ext_obj_dest[new_id+i] = bb_ext_obj
                self.building_text_ext_dest.files[new_id+i] = self.building_text_ext_source.files[old_id]
        else:
            if old_id in self.cache.building_int:
                return self.cache.building_int[old_id]
            self.cache.building_int[old_id] = new_id = (new_area_id - 210) if new_area_id >= 210 else ((new_area_id - 2) // 4)
            self.building_text_int_dest.files.extend((b'', ) * (new_id - len(self.building_text_int_dest.files) + 1))
            self.building_bundle_int_dest.files.extend((b'', ) * (new_id - len(self.building_bundle_int_dest.files) + 1))
            bb_int_obj = BuildingsBundle.from_bytes(self.building_bundle_int_source.files[old_id])
            self.building_bundle_int_obj_dest[new_id] = bb_int_obj
            self.building_text_int_dest.files[new_id] = self.building_text_int_source.files[old_id]
        return new_id

    def port_area(self, old_id: int) -> tuple[Area, int]:
        if old_id not in self.cache.area:
            self.cache.area[old_id] = len(self.areas_dest)
            area = self.areas_source[old_id].copy()
            self.areas_dest.extend((area, ) * 1)  # * 4
            area.building = self.port_buildings(area.building, self.cache.area[old_id], area.exterior)
            area.textures = self.port_textures(area.textures)
            area.animations = self.port_animations(area.animations) if area.animations != 255 else area.animations
            area.frames = self.port_frames(area.frames) if area.frames != 255 else area.frames
            area.lights = self.port_lights(area.lights)
            area.outlines = area.outlines if area.outlines in (0, 1, 2, 3, 255) else 0
            area.model_colors = area.model_colors if area.model_colors in (0, 1) else 0
        return self.areas_dest[self.cache.area[old_id]], self.cache.area[old_id]

    def port_entities_fix_warps(self, old_id: int, zone_id: int) -> int:
        new_id = len(self.entities_files_dest.files)
        self.entities_files_dest.files.append(b'\0' * 8)
        old_entities = Entities.from_bytes(self.entities_files_source.files[old_id])
        entities = Entities([], [], old_entities.warps, [], b'')
        self.entities_obj_dest[new_id] = entities
        for i in range(len(entities.warps)):
            if entities.warps[i].zone not in self.cache.zone:
                entities.warps[i].zone = zone_id
                entities.warps[i].warp = i
            else:
                entities.warps[i].zone = self.cache.zone[entities.warps[i].zone]
                other_warp = self.entities_obj_dest[self.zones_dest[entities.warps[i].zone].entities].warps[entities.warps[i].warp]
                other_warp.zone = zone_id
                other_warp.warp = i
        return new_id

    def connect_warps(self, zone_1: int, warp_1: int, zone_2: int, warp_2: int):
        self.log("Connecting", zone_1, warp_1, "to", zone_2, warp_2)
        zone_1_ent_id = self.zones_dest[zone_1].entities
        zone_2_ent_id = self.zones_dest[zone_2].entities
        if zone_1_ent_id not in self.entities_obj_dest:
            self.entities_obj_dest[zone_1_ent_id] = Entities.from_bytes(self.entities_files_dest.files[zone_1_ent_id])
        if zone_2_ent_id not in self.entities_obj_dest:
            self.entities_obj_dest[zone_2_ent_id] = Entities.from_bytes(self.entities_files_dest.files[zone_2_ent_id])
        zone_1_ent = self.entities_obj_dest[zone_1_ent_id]
        zone_2_ent = self.entities_obj_dest[zone_2_ent_id]
        zone_1_ent.warps[warp_1].zone = zone_2
        zone_1_ent.warps[warp_1].warp = warp_2
        zone_2_ent.warps[warp_2].zone = zone_1
        zone_2_ent.warps[warp_2].warp = warp_1

    def port_zone(self, zone_id: int, bgm: int = 1018, parent: int = -1, port_matrix: bool | Literal["notnull"] = False,
                  include_map_replace: bool = True, dest_zone_id: int = -1, dest_encounter_id: int = -1,
                  dest_text_id: int = -1) -> tuple[Zone, int]:
        self.log(f"Porting zone {zone_id}...")
        zone = self.zones_source[zone_id].copy()
        new_zone_id = len(self.zones_dest) if dest_zone_id == -1 else dest_zone_id
        self.cache.zone[zone_id] = new_zone_id
        while len(self.zones_dest) <= new_zone_id:
            # Let's put in the same zone instance every time because I hope I won't screw it up idk
            self.zones_dest.append(zone)

        # zone.map_type unchanged
        zone.npc_info_cache = 16
        old_area_id = zone.area
        area, zone.area = self.port_area(old_area_id)
        if area.exterior:
            self.port_area(old_area_id+1)
            self.port_area(old_area_id+2)
            self.port_area(old_area_id+3)
        matrix, zone.matrix = (None, zone.matrix) if not port_matrix or (port_matrix == "notnull" and not zone.matrix) \
            else self.port_matrix(zone.matrix, include_map_replace)
        zone.scripts = 114
        zone.init_scripts = 115
        zone.text = self.port_texts(zone.text) if dest_text_id == -1 else dest_text_id
        zone.bgm_spring = bgm
        zone.bgm_summer = bgm
        zone.bgm_autumn = bgm
        zone.bgm_winter = bgm
        zone.encounter = self.port_encounters(zone.encounter, dest_encounter_id) if zone.encounter != 0x1FFF else 0x1FFF
        zone.unknown = 0 if zone.encounter != 0x1FFF else 7
        zone.entities = self.port_entities_fix_warps(zone.entities, new_zone_id)
        zone.parent_zone = parent if parent != -1 else new_zone_id
        zone.location_name = 2
        # zone.location_name_display/weather/actor_matrix unchanged
        # zone.camera = self.port_camera(zone.camera)      Seems to be broken
        zone.camera = 0
        # zone.map_transition unchanged
        zone.bg_battle = min(17, zone.bg_battle)
        # zone.enable_* unchanged
        zone.matrix_cam_boundaries = self.port_cam_bounds(zone.matrix_cam_boundaries)
        zone.name_icon = 0
        zone.difficulty = 0
        # zone.name_icon/difficulty/fly_* unchanged

        self.log(zone)
        self.log(area)
        self.log(matrix)
        self.log(f"Ported to new zone ID {new_zone_id}")
        return zone, new_zone_id

    def fix_building_ids(self):
        buildext_old_new: dict[int, dict[int, int]] = {}
        buildint_old_new: dict[int, dict[int, int]] = {}
        for zone_id in range(len(self.zones_dest)):
            zone = self.zones_dest[zone_id]
            area = self.areas_dest[zone.area]
            mapper = buildext_old_new if area.exterior else buildint_old_new
            bundle_objs = self.building_bundle_ext_obj_dest if area.exterior else self.building_bundle_int_obj_dest
            if area.building not in bundle_objs:  # Assuming area.building is always correctly set, even if unused
                continue
            this_bundle = bundle_objs[area.building]
            next_available_id = 200
            if zone.area not in mapper:
                mapper[zone.area] = {}
            for prop_res in this_bundle.resources:
                if prop_res.res_id >= 400:
                    if prop_res.res_id not in mapper[zone.area]:
                        while next_available_id in mapper[zone.area].values():
                            next_available_id += 1
                        mapper[zone.area][prop_res.res_id] = next_available_id
                    prop_res.res_id = mapper[zone.area][prop_res.res_id]
                if prop_res.door_id >= 400:
                    if prop_res.door_id not in mapper[zone.area]:
                        while next_available_id in mapper[zone.area].values():
                            next_available_id += 1
                        mapper[zone.area][prop_res.door_id] = next_available_id
                    prop_res.door_id = mapper[zone.area][prop_res.door_id]
            if zone.matrix not in self.matrices_obj_dest:
                self.matrices_obj_dest[zone.matrix] = Matrix.from_bytes(self.matrices_dest.files[zone.matrix])
            matrix = self.matrices_obj_dest[zone.matrix]
            if not matrix.zones:
                this_chunks = matrix.chunks
            else:
                this_chunks = tuple(matrix.chunks[i] for i in range(len(matrix.chunks)) if matrix.zones[i] == zone_id)
            for chunk_id in this_chunks:
                if chunk_id not in self.containers_obj_dest:
                    continue
                chunk = self.containers_obj_dest[chunk_id]
                for b_property in chunk.buildings.props:
                    if b_property.id in mapper[zone.area]:
                        b_property.id = mapper[zone.area][b_property.id]

    def write(self, files_dump: dict[str, bytes | bytearray]):
        self.log("Start writing to destination ROM instance...")
        arm9 = bytearray(codeCompression.decompress(self.dest.arm9))
        self.log("Decompressed arm9")
        if self.dest.name[8:9] == b'W':
            arm9[0x100cc:0x100ce] = len(self.areas_dest).to_bytes(2, "little")
        else:
            arm9[0x100b0:0x100b2] = len(self.areas_dest).to_bytes(2, "little")
        self.log("Fixed area count")
        arm9 = bytearray(codeCompression.compress(arm9, True))  # TODO use a global arm9 object that is then recompressed only once
        self.log("Compressed arm9")
        arm9[0xfc4:0xfc7] = (len(arm9) + 0x4000).to_bytes(3, "little")
        self.log("Fixed arm9 length")
        self.dest.arm9 = bytes(arm9)
        self.log("Fixed arm9")
        files_dump["arm9"] = self.dest.arm9

        system_texts_source = NARC(self.source.getFileByName("a/0/0/2"))
        system_texts_dest = NARC(self.dest.getFileByName("a/0/0/2"))
        locname_text_src = decode(system_texts_source.files[109])
        locname_text_dest = decode(system_texts_dest.files[89])
        locname_text_dest[0].extend(locname_text_src[0][len(locname_text_dest):])
        system_texts_dest.files[89] = encode(locname_text_dest)
        system_texts = system_texts_dest.save()
        self.dest.setFileByName("a/0/0/2", system_texts)
        self.log("Extended location names")
        files_dump["a002"] = system_texts

        self.zones_narc_dest.files[0] = b''.join(zone.to_bytes() for zone in self.zones_dest)
        self.mapreplace_narc_dest.files[0] = b''.join(mapreplace.to_bytes() for mapreplace in self.mapreplace_dest)
        areas_dest = b''.join(area.to_bytes() for area in self.areas_dest)
        self.fix_building_ids()
        for container_id, container in self.containers_obj_dest.items():
            self.containers_dest.files[container_id] = container.to_bytes()
        for matrix_id, matrix in self.matrices_obj_dest.items():
            self.matrices_dest.files[matrix_id] = matrix.to_bytes()
        for entities_id, entities in self.entities_obj_dest.items():
            self.entities_files_dest.files[entities_id] = entities.to_bytes()
        for bb_ext_id, bb_ext in self.building_bundle_ext_obj_dest.items():
            self.building_bundle_ext_dest.files[bb_ext_id] = bb_ext.to_bytes()
        for bb_int_id, bb_int in self.building_bundle_int_obj_dest.items():
            self.building_bundle_int_dest.files[bb_int_id] = bb_int.to_bytes()
        self.log("Compiled structures")

        self.dest.setFileByName("a/0/1/2", (last_file := self.zones_narc_dest.save()))
        files_dump["a012"] = last_file
        self.dest.setFileByName("a/0/1/3", areas_dest)
        files_dump["a013"] = areas_dest
        self.dest.setFileByName("a/0/0/8", (last_file := self.containers_dest.save()))
        files_dump["a008"] = last_file
        self.dest.setFileByName("a/0/0/9", (last_file := self.matrices_dest.save()))
        files_dump["a009"] = last_file
        self.dest.setFileByName("a/0/1/0", (last_file := self.mapreplace_narc_dest.save()))
        files_dump["a010"] = last_file
        self.dest.setFileByName("a/0/0/3", (last_file := self.texts_dest.save()))
        files_dump["a003"] = last_file
        self.dest.setFileByName("a/1/2/6", (last_file := self.encounters_dest.save()))
        files_dump["a126"] = last_file
        self.dest.setFileByName("a/1/2/5", (last_file := self.entities_files_dest.save()))
        files_dump["a125"] = last_file
        self.dest.setFileByName("a/1/0/8", (last_file := self.cam_boundaries_dest.save()))
        files_dump["a108"] = last_file
        self.dest.setFileByName("a/0/6/0", (last_file := self.cam_dest.save()))
        files_dump["a060"] = last_file
        self.dest.setFileByName("a/1/7/6", (last_file := self.building_text_ext_dest.save()))
        files_dump["a176"] = last_file
        self.dest.setFileByName("a/1/7/7", (last_file := self.building_text_int_dest.save()))
        files_dump["a177"] = last_file
        self.dest.setFileByName("a/2/2/9", (last_file := self.building_bundle_ext_dest.save()))
        files_dump["a229"] = last_file
        self.dest.setFileByName("a/2/3/0", (last_file := self.building_bundle_int_dest.save()))
        files_dump["a230"] = last_file
        self.dest.setFileByName("a/0/1/4", (last_file := self.textures_dest.save()))
        files_dump["a014"] = last_file
        self.dest.setFileByName("a/0/6/9", (last_file := self.animations_dest.save()))
        files_dump["a069"] = last_file
        self.dest.setFileByName("a/0/7/0", (last_file := self.frames_dest.save()))
        files_dump["a070"] = last_file
        self.dest.setFileByName("a/0/6/1", (last_file := self.lights_dest.save()))
        files_dump["a061"] = last_file
        self.log("Done with writing to ROM instance")
