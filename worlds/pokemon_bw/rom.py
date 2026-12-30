import os
import pathlib
from zipfile import ZipFile, ZIP_DEFLATED

import orjson

import Utils
import NetUtils
from settings import get_settings
from worlds.Files import APAutoPatchInterface
from typing import TYPE_CHECKING, Any, Dict, Callable

from .data.version.game import name as game_name, patch_suffix

if TYPE_CHECKING:
    from . import PokemonBWWorld


class BWPatchAttributes:
    world: "PokemonBWWorld"

    def get_file(self, file: str) -> bytes: ...


class PokemonBlackPatch(APAutoPatchInterface, BWPatchAttributes):
    game = game_name
    patch_file_ending = ".apblack" + patch_suffix
    result_file_ending = ".nds"

    def __init__(self, path: str, player=None, player_name="", world=None):
        self.world = world
        self.files: dict[str, bytes] = {}
        super().__init__(path, player, player_name, "")

    def write_contents(self, opened_zipfile: ZipFile) -> None:
        super().write_contents(opened_zipfile)
        PatchMethods.write_contents(self, opened_zipfile)

    def get_manifest(self) -> Dict[str, Any]:
        return PatchMethods.get_manifest(self, super().get_manifest())

    def patch(self, target: str) -> None:
        PatchMethods.patch(self, target, "black")

    def read_contents(self, opened_zipfile: ZipFile) -> Dict[str, Any]:
        return PatchMethods.read_contents(self, opened_zipfile, super().read_contents(opened_zipfile))

    def get_file(self, file: str) -> bytes:
        return PatchMethods.get_file(self, file)


class PokemonWhitePatch(APAutoPatchInterface, BWPatchAttributes):
    game = game_name
    patch_file_ending = ".apwhite" + patch_suffix
    result_file_ending = ".nds"

    def __init__(self, path: str, player=None, player_name="", world=None):
        self.world = world
        self.files: dict[str, bytes] = {}
        super().__init__(path, player, player_name, "")

    def write_contents(self, opened_zipfile: ZipFile) -> None:
        super().write_contents(opened_zipfile)
        PatchMethods.write_contents(self, opened_zipfile)

    def get_manifest(self) -> Dict[str, Any]:
        return PatchMethods.get_manifest(self, super().get_manifest())

    def patch(self, target: str) -> None:
        PatchMethods.patch(self, target, "white")

    def read_contents(self, opened_zipfile: ZipFile) -> Dict[str, Any]:
        return PatchMethods.read_contents(self, opened_zipfile, super().read_contents(opened_zipfile))

    def get_file(self, file: str) -> bytes:
        return PatchMethods.get_file(self, file)


class PokemonBWDynamicPatch(APAutoPatchInterface, BWPatchAttributes):
    game = game_name
    patch_file_ending = ".apbw" + patch_suffix
    result_file_ending = ".nds"

    def __init__(self, path: str, player=None, player_name="", world=None):
        self.world = world
        self.files: dict[str, bytes] = {}
        super().__init__(path, player, player_name, "")

    def write_contents(self, opened_zipfile: ZipFile) -> None:
        super().write_contents(opened_zipfile)
        PatchMethods.write_contents(self, opened_zipfile)

    def get_manifest(self) -> Dict[str, Any]:
        return PatchMethods.get_manifest(self, super().get_manifest())

    def patch(self, target: str) -> None:
        PatchMethods.patch(self, target, "dynamic")

    def read_contents(self, opened_zipfile: ZipFile) -> Dict[str, Any]:
        return PatchMethods.read_contents(self, opened_zipfile, super().read_contents(opened_zipfile))

    def get_file(self, file: str) -> bytes:
        return PatchMethods.get_file(self, file)


PokemonBWPatch = PokemonBlackPatch | PokemonWhitePatch | PokemonBWDynamicPatch


class PatchMethods:

    @staticmethod
    def write_contents(patch: PokemonBWPatch, opened_zipfile: ZipFile) -> None:
        from .patch.procedures import (write_text, write_wild_pokemon, write_trainer_pokemon,
                                       modify_rates, write_evolutions, write_stats, write_levelup_movesets,
                                       write_move_data, write_type_chart, write_egg_species, write_static_pokemon,
                                       write_scripts)
        from .plugins.generate import plugins_write_patch

        procedures: list[str] = ["base_patch", "write_text", "write_scripts"]
        write_text.write_plando(patch, opened_zipfile)
        write_scripts.write_patch(patch, opened_zipfile)
        if patch.world.options.season_control != "vanilla":
            procedures.append("season_patch")
        # if patch.world.options.reusable_tms.current_key in ("no", "off_please", "im_serious_no", "im_a_masochist"):
        #     procedures.append("tms_patch")
        if "backport" in patch.world.options.b2w2_backport:
            procedures.append("write_backport")
        if any(encounter.write for encounter in patch.world.wild_encounter.values()):
            procedures.append("write_wild_pokemon")
            write_wild_pokemon.write_patch(patch, opened_zipfile)
        if patch.world.options.randomize_trainer_pokemon.is_randomize:
            procedures.append("write_trainer_pokemon")
            write_trainer_pokemon.write_species(patch, opened_zipfile)
        if any(data.write for data in patch.world.static_encounter.values()):
            procedures.append("write_static_pokemon")
            write_static_pokemon.write_patch(patch, opened_zipfile)
        if patch.world.options.modify_encounter_rates != "vanilla":
            procedures.append("modify_rates")
            modify_rates.write_patch(patch, opened_zipfile)
        w_stats = 0
        for species_data in patch.world.species_entries.values():
            w_stats |= species_data.write
        if w_stats & 0b1:
            procedures.append("write_evolutions")
            write_evolutions.write_patch(patch, opened_zipfile)
        if w_stats & 0b111101101:
            procedures.append("write_stats")
            write_stats.write_patch(patch, opened_zipfile)
        if w_stats & 0b10000:
            procedures.append("write_levelup_movesets")
            write_levelup_movesets.write_patch(patch, opened_zipfile)
        if w_stats & 0b1000000000:
            procedures.append("write_egg_species")
            write_egg_species.write_patch(patch, opened_zipfile)
        if any(data.write & 1 for data in patch.world.move_entries.values()):
            procedures.append("write_move_data")
            write_move_data.write_patch(patch, opened_zipfile)
        if any(effect != 0xff for effect in patch.world.type_chart.values()):
            procedures.append("write_type_chart")
            write_type_chart.write_patch(patch, opened_zipfile)
        if patch.world.options.decrease_trainer_eyesight:
            procedures.append("write_trainer_eyesight")

        plugins_write_patch(patch.world, opened_zipfile)

        opened_zipfile.writestr("procedures.txt", "\n".join(procedures))
        opened_zipfile.writestr("slot_data.json",
                                orjson.dumps(NetUtils.convert_to_base_types(patch.world.extended_slot_data())))

    @staticmethod
    def get_manifest(patch: PokemonBWPatch, manifest: dict[str, Any]) -> Dict[str, Any]:
        from .data import version

        manifest["bw_patch_format"] = version.patch_file()
        return manifest

    @staticmethod
    def patch(patch: PokemonBWPatch, target: str, version_name: str) -> None:
        from .data import version

        patch.read()

        if pathlib.Path(target).exists():
            with open(target, "rb") as f:
                header_part = f.read(0xA0)
            # This doesn't check for the pre-release bit, thereby always re-patching.
            # Maybe keep that for debugging purposes?
            found_rom_version = tuple(header_part[0x9D:0xA0])
            if version.rom() == found_rom_version:
                return

        from .ndspy.rom import NintendoDSRom
        from .patch.procedures import (base_patch, season_patch, write_wild_pokemon, write_trainer_pokemon, write_text,
                                       modify_rates, write_evolutions, write_stats, write_levelup_movesets, tms_patch,
                                       write_move_data, write_type_chart, write_egg_species, write_scripts,
                                       write_static_pokemon, write_backport, write_trainer_eyesight)
        from .plugins.patch import plugins_patch

        patch_procedures: dict[str, Callable[[NintendoDSRom, str, PokemonBWPatch,
                                              dict[str, bytes | bytearray]], None]] = {
            "base_patch": base_patch.patch,
            "season_patch": season_patch.patch,
            "tms_patch": tms_patch.patch,
            "write_backport": write_backport.patch,
            "write_wild_pokemon": write_wild_pokemon.patch,
            "write_trainer_pokemon": write_trainer_pokemon.patch_species,
            "write_static_pokemon": write_static_pokemon.patch,
            "modify_rates": modify_rates.patch,
            "write_text": write_text.patch,
            "write_evolutions": write_evolutions.patch,
            "write_stats": write_stats.patch,
            "write_levelup_movesets": write_levelup_movesets.patch,
            "write_egg_species": write_egg_species.patch,
            "write_move_data": write_move_data.patch,
            "write_type_chart": write_type_chart.patch,
            "write_scripts": write_scripts.patch,
            "write_trainer_eyesight": write_trainer_eyesight.patch,
        }

        files_dump: dict[str, bytes | bytearray] = {}
        base_data = get_base_rom_bytes(version_name)
        rom = NintendoDSRom(base_data)
        procedures: list[str] = str(patch.get_file("procedures.txt"), "utf-8").splitlines()
        for prod in procedures:
            patch_procedures[prod](rom, __name__, patch, files_dump)
        plugins_patch(patch, rom, files_dump)
        if get_settings()["pokemon_bw_settings"]["extract_text"]:
            from .patch.text import text_extractor
            text_extractor.extract(rom, target)

        with open(target, 'wb') as f:
            finished = rom.save(updateDeviceCapacity=True)
            k = 1
            while k < len(finished):
                k <<= 1
            f.write(finished + b'\0' * (k - len(finished)))
        if get_settings()["pokemon_bw_settings"]["dump_patched_files"]:
            with ZipFile(target.replace(".nds", "_files_dump.zip"), "w", ZIP_DEFLATED, True, 9) as dump:
                for path, data in files_dump.items():
                    dump.writestr(path, data)

    @staticmethod
    def read_contents(patch: PokemonBWPatch, opened_zipfile: ZipFile,
                      manifest: Dict[str, Any]) -> Dict[str, Any]:
        from .data import version

        for file in opened_zipfile.namelist():
            if file not in ["archipelago.json"]:
                patch.files[file] = opened_zipfile.read(file)

        found_version: tuple[int, ...] = tuple(manifest["bw_patch_format"])
        accept = version.patch_accept(found_version)

        if accept == 1:
            raise Exception(f"File (patch version: {version_str(manifest['bw_patch_format'])}) too new "
                            f"for this apworld (patch version: {version_str(version.patch_file())}). "
                            f"Please update your apworld.")
        elif accept == -1:
            raise Exception(f"File (patch version: {version_str(manifest['bw_patch_format'])}) too old "
                            f"for this apworld (patch version: {version_str(version.patch_file())}). "
                            f"Either re-generate your world or downgrade to an older apworld version.")

        return manifest

    @staticmethod
    def get_file(patch: PokemonBWPatch, file: str) -> bytes:
        if file not in patch.files:
            patch.read()
        return patch.files[file]


def get_base_rom_bytes(version: str, file_name: str = "") -> bytes:
    if not file_name:
        file_name = get_base_rom_path(version, file_name)
    with open(file_name, "rb") as file:
        base_rom_bytes = bytes(file.read())
    return base_rom_bytes


def get_base_rom_path(version: str, file_name: str = "") -> str:
    if not file_name:
        file_name = get_settings()["pokemon_bw_settings"][f"{version}_rom"]
    if not os.path.exists(file_name):
        file_name = Utils.user_path(file_name)
    return file_name


def version_str(ver: tuple[int, ...]) -> str:
    return ".".join(str(i) for i in ver)


def validate(version: str, file_name: str):
    with open(file_name, "rb", buffering=0) as f:
        header = f.read(18)
    full = (b'POKEMON\x20B\0\0\0IRBO01', b'POKEMON\x20W\0\0\0IRAO01')

    if version == "bw2":
        if header[:12] not in (b'POKEMON\x20B2\0\0', b'POKEMON\x20W2\0\0'):
            raise ValueError(f"Supplied backport ROM appears to not be a copy of Pokémon Black 2 or White 2 "
                             f"Version ({header}).")
    elif version == "dynamic":
        if header not in full:
            if b'IRA' in header:
                raise ValueError("Supplied base ROM appears to be a non-english copy of Pokémon White Version. "
                                 "However, this apworld requires an english copy.")
            elif b'IRB' in header:
                raise ValueError("Supplied base ROM appears to be a non-english copy of Pokémon Black Version. "
                                 "However, this apworld requires an english copy.")
            else:
                raise ValueError(f"Supplied base ROM appears to not be an english copy of Pokémon Black or White "
                                 f"Version ({header}).")
    else:
        stuff = ((full[0], b'IRA', b'IRB', "Black", "White")
                 if version == "black" else
                 (full[1], b'IRB', b'IRA', "White", "Black"))
        if header != stuff[0]:
            if stuff[1] in header:
                raise ValueError(f"Supplied base ROM appears to be a copy of Pokémon {stuff[4]} Version. However, "
                                 f"this patch file requires an english copy of Pokémon {stuff[3]} Version.")
            elif stuff[2] in header:
                raise ValueError(f"Supplied base ROM appears to be a non-english copy of Pokémon {stuff[3]} Version. "
                                 f"However, this apworld requires an english copy.")
            else:
                raise ValueError(f"Supplied base ROM appears to not be an english copy of Pokémon {stuff[3]} Version "
                                 f"({header}).")
