import datetime
import logging
import os
from typing import ClassVar, Mapping, Any, TextIO, Self

import settings
from BaseClasses import MultiWorld, Tutorial, Region, Item, CollectionState
from Options import Option
from worlds.AutoWorld import World, WebWorld
from . import items, locations, options, bizhawk_client, rom, groups, tracker
from .generate import EncounterEntry, StaticEncounterEntry, TradeEncounterEntry, TrainerPokemonEntry, SpeciesEntry, \
    MoveEntry, CounterList
from .data import RulesDict
from .data.version.game import name as game_name
from .plugins import Plugin
from .options.groups import option_groups
from .mixin import EncounterMixinData, PokemonBWMixin, collect_encounter, remove_encounter

bizhawk_client.register_client()


class PokemonBWSettings(settings.Group):

    class PokemonBlackRomFile(settings.UserFilePath):
        """File name of your Pokémon Black Version ROM"""
        description = "Pokemon Black Version ROM"
        copy_to = "PokemonBlack.nds"

        @classmethod
        def validate(cls, path: str) -> None:
            rom.validate("black", path)

    class PokemonWhiteRomFile(settings.UserFilePath):
        """File name of your Pokémon White Version ROM"""
        description = "Pokemon White Version ROM"
        copy_to = "PokemonWhite.nds"

        @classmethod
        def validate(cls, path: str) -> None:
            rom.validate("white", path)

    class PokemonBWDynamicRomFile(settings.UserFilePath):
        """File name of your Pokémon Black OR White Version ROM,
        if you chose dynamic as the version in your player options"""
        description = "Pokemon Black or White Version ROM"
        copy_to = "PokemonBWDynamic.nds"

        @classmethod
        def validate(cls, path: str) -> None:
            rom.validate("dynamic", path)

        def browse(self, *args, **kwargs) -> Self | None:
            dst = self.__class__(PokemonBWSettings.PokemonBlackRomFile.copy_to)
            if dst.exists():
                return dst
            dst = self.__class__(PokemonBWSettings.PokemonWhiteRomFile.copy_to)
            if dst.exists():
                return dst
            return super().browse(*args, **kwargs)

    class PokemonB2W2DynamicRomFile(settings.UserFilePath):
        """File name of your Pokémon Black 2 or White 2 Version ROM,
        required for the BW2 Backport option"""
        description = "Pokemon Black 2 or White 2 Version ROM"
        copy_to = "PokemonB2W2Dynamic.nds"

        @classmethod
        def validate(cls, path: str) -> None:
            rom.validate("bw2", path)

        def browse(self, *args, **kwargs) -> Self | None:
            dst = self.__class__("PokemonBlack2.nds")
            if dst.exists():
                return dst
            dst = self.__class__("PokemonWhite2.nds")
            if dst.exists():
                return dst
            return super().browse(*args, **kwargs)

    class UTPackPath(settings.FilePath):
        """Path to the user's Pokémon Black and White Poptracker Pack."""
        required = False
        ut_dialog_name = "Select Pokemon BW PopTracker Pack Zip File"

    class RemoveCollectedFieldItems(settings.Bool):
        """Toggles whether overworld and hidden items should be automatically removed
        if collected by another player."""

    class EnableEncounterPlando(settings.Bool):
        """Toggles whether Encounter Plando is enabled for players in generation.
        If disabled, yamls that use Encounter Plando do not raise OptionErrors, but
        display a warning."""

    class EnableStatsPlando(settings.Bool):
        """Toggles whether Stats Plando is enabled for players in generation.
        If disabled, yamls that use Stats Plando do not raise OptionErrors, but display
        a warning."""

    class EnableMoveDataPlando(settings.Bool):
        """Toggles whether Move Data Plando is enabled for players in generation.
        If disabled, yamls that use Move Data Plando do not raise OptionErrors, but
        display a warning."""

    class DumpPatchedFiles(settings.Bool):
        """If enabled, files inside the rom that are changed as part of the patching
        process (except for base patches) will be dumped into a zip file next to the
        patched rom (for debug purposes)."""

    class EnableArm7ExpansionTest(settings.Bool):
        """Deprecated setting, originally used for testing purposes."""

    class ExtractText(settings.Bool):
        """If enabled, running a patch file for this game will also produce a text file
        containing all ingame text alongside the rom."""

    class ExtendedSpoiler(settings.Bool):
        """If enabled, various randomized data (e.g. trainer teams, base stats, levelup
        movesets, ...) are written to the spoiler log as well, but only if they are
        randomized or plando'd."""

    class PluginSettings(dict[str, Any]):
        """This can be used to define certain settings that are used by plugins.
        The main apworld will ignore this setting entirely."""

    black_rom: PokemonBlackRomFile = PokemonBlackRomFile(PokemonBlackRomFile.copy_to)
    white_rom: PokemonWhiteRomFile = PokemonWhiteRomFile(PokemonWhiteRomFile.copy_to)
    dynamic_rom: PokemonBWDynamicRomFile = PokemonBWDynamicRomFile(PokemonBWDynamicRomFile.copy_to)
    b2w2_rom: PokemonB2W2DynamicRomFile = PokemonB2W2DynamicRomFile(PokemonB2W2DynamicRomFile.copy_to)
    ut_pack_path: UTPackPath | str = UTPackPath()
    # remove_collected_field_items: RemoveCollectedFieldItems | bool = False
    enable_encounter_plando: EnableEncounterPlando | bool = True
    enable_stats_plando: EnableStatsPlando | bool = True
    enable_move_data_plando: EnableMoveDataPlando | bool = True
    dump_patched_files: DumpPatchedFiles | bool = False
    enable_arm7_expansion_test: EnableArm7ExpansionTest | bool = False
    extract_text: ExtractText | bool = False
    extended_spoiler: ExtendedSpoiler | bool = False
    plugin_settings: PluginSettings = {}


class PokemonBWWeb(WebWorld):
    rich_text_options_doc = True
    theme = ("grassFlowers", "ocean", "dirt", "ice")[(datetime.datetime.now().month - 1) % 4]
    option_groups = option_groups
    game_info_languages = ["en"]
    setup_en = Tutorial(
        "Multiworld Setup Guide",
        "A guide to playing Pokémon Black and White with Archipelago:",
        "English",
        "setup_en.md",
        "setup/en",
        ["BlastSlimey"]
    )
    tutorials = [setup_en]


class PokemonBWWorld(World):
    """
    Pokémon Black and White are the introduction to the fifth generation of the Pokémon franchise.
    Travel through the Unova region, catch a variety of brand-new Pokémon you have never seen before,
    collect the eight gym badges, fight Team Plasma, who claim to be the saviors of all the Pokémon,
    and become the champion of the region.
    These games present themselves in 2.5D graphics,
    while still using the well-known grid-based movement mechanics and battle UI.
    """
    game = game_name
    options_dataclass = options.PokemonBWOptions
    options: options.PokemonBWOptions
    topology_present = True
    web = PokemonBWWeb()
    item_name_to_id = items.get_item_lookup_table()
    location_name_to_id = locations.get_location_lookup_table()
    settings_key = "pokemon_bw_settings"
    settings: ClassVar[PokemonBWSettings]
    item_name_groups = groups.get_item_groups()
    location_name_groups = groups.get_location_groups()

    distances_by_sphere: ClassVar[dict[int, dict[str, int]]] = {}
    max_distance_by_sphere: ClassVar[int] = 0

    ut_can_gen_without_yaml = True
    glitches_item_name = "Out of logic"
    tracker_world = {
        "map_page_folder": "tracker",
        "external_pack_key": "ut_pack_path",
        "map_page_maps": "maps/maps.json",
        "map_page_locations": [
            "locations/locations.json",
            "locations/submaps_cities.json",
            "locations/submaps_dungeons.json",
            "locations/submaps_routes.json",
            "locations/old_compat.json",
        ],
        "map_page_index": tracker.map_page_index,
        "map_page_setting_key": "pokemon_bw_map_single_{team}_{player}",
    }

    def __init__(self, multiworld: MultiWorld, player: int):
        super().__init__(multiworld, player)

        from .data.version import ap_minimum
        from Utils import version_tuple
        if version_tuple < ap_minimum():
            raise Exception(f"Archipelago version too old for Pokémon BW "
                            f"(requires minimum {ap_minimum()}, found {version_tuple}")

        self.strength_species: set[tuple[int, int]] = set()
        self.cut_species: set[tuple[int, int]] = set()
        self.fly_species: set[tuple[int, int]] = set()
        self.surf_species: set[tuple[int, int]] = set()
        self.dive_species: set[tuple[int, int]] = set()
        self.waterfall_species: set[tuple[int, int]] = set()
        self.flash_species: set[tuple[int, int]] = set()
        self.fighting_type_species: set[tuple[int, int]] = set()  # Needed for challenge rock outside of pinwheel forest
        self.studio_castelia_type_species: set[tuple[int, int]] = set()
        self.to_be_filled_locations: int = 0
        self.seed: int = 0
        self.to_be_locked_items: dict[str, list[items.PokemonBWItem] | dict[str, items.PokemonBWItem]] = {}
        self.wild_encounter: dict[tuple[int, int, int], EncounterEntry] = {}
        self.static_encounter: dict[str, StaticEncounterEntry] = {}
        self.trade_encounter: dict[str, TradeEncounterEntry] | None = None
        self.trainer_teams: list[TrainerPokemonEntry] | None = None
        self.level_by_region: dict[str, int] = {}
        self.tracker_evolutions: list[list[tuple[int, int, int]]]
        self.dexsanity_numbers: dict[str, list[int]] = {}
        self.disallowed_all_seen: list[int] = []
        self.disallowed_all_seen_forms: list[int] = []
        self.disallowed_all_seen_male: list[int] = []
        self.disallowed_all_seen_female: list[int] = []
        self.regions: dict[str, Region] | None = None
        self.region_distances: dict[str, int] | None = None
        self.max_distance: int = 0
        self.prepare_text = None
        self.rules_dict: RulesDict | None = None
        self.master_ball_seller_cost: int = 0
        self.filler_nested: list[str | list] | None = None
        self.slot_data_cache: dict[str, Any] | None = None
        self.species_entries: dict[str, SpeciesEntry] | None = None
        self.species_entries_by_id: dict[tuple[int, int], SpeciesEntry] | None = None
        self.plugins: list[Plugin] | None = None
        self.other_locations_species: tuple[int, int] | None = None
        self.studio_castelia_type: str | None = None
        self.driftveil_random_tm: str | None = None
        self.driftveil_random_move_id: int = 0
        self.move_entries: dict[str, MoveEntry] | None = None
        self.type_chart: dict[tuple[str, str], int] | None = None
        self.catchable_species_data: dict[str, SpeciesEntry] | None = None
        self.starting_season: str = "Spring"
        self.mixin_data: dict[str, EncounterMixinData] = {}
        self.trainer_spheres: CounterList[int] = CounterList()
        self.method_spheres: list[tuple[dict[str, int], ...]] = []
        self.max_sphere = 1
        self.disabled_ow_items: list[str] | None = None
        self.disabled_hidden_items: list[str] | None = None
        self.special_fly_unlocks: tuple[str | None, str | None] = None, None
        self.auto_seen = 0

        self.ut_active: bool = False
        self.location_id_to_alias: dict[int, str] = {}

    def generate_early(self) -> None:
        from .generate.pokemon import species
        from .generate.move_data.randomize import generate_move_data
        from .generate.encounter.randomize import create_encounter
        from .data import version
        from .plugins import load_plugins
        from .plugins.generate import plugins_generate_early, plugins_fill_rules, plugins_generate_encounters

        # Load values from UT if this is a regenerated world
        if hasattr(self.multiworld, "re_gen_passthrough"):
            if self.game in self.multiworld.re_gen_passthrough:
                self.ut_active = True
                re_ge_slot_data: dict[str, Any] = self.multiworld.re_gen_passthrough[self.game]
                re_gen_options: dict[str, Any] = re_ge_slot_data["options"]
                # Populate options from UT
                for key, value in re_gen_options.items():
                    opt: Option | None = getattr(self.options, key, None)
                    if opt is not None:
                        setattr(self.options, key, opt.from_any(value))
                self.seed = re_ge_slot_data["seed"]
                loaded_ut_version = re_ge_slot_data.get("ut_compatibility", (0, 3, 2))
                if version.ut() != loaded_ut_version:
                    logging.warning("UT compatibility mismatch detected. You can continue tracking with this "
                                    "apworld version, but tracking might not be entirely accurate.")

        if not self.ut_active:
            self.seed = self.random.getrandbits(64)

        self.random.seed(self.seed)

        options.fix_deprecated(self)

        self.plugins = load_plugins(world=self)
        plugins_generate_early(self)

        cost_start, cost_end = 999999, -1
        for modifier in self.options.master_ball_seller.value:
            if modifier.casefold().startswith("cost"):
                if modifier.casefold().endswith("free"):
                    cost = 0
                else:
                    cost = int(modifier[modifier.index(" ")+1:])
                cost_start = min(cost_start, cost)
                cost_end = max(cost_end, cost)
        self.master_ball_seller_cost = self.random.randrange(cost_start, cost_end+1, 500) if cost_end != -1 else 3000

        self.regions = locations.get_regions(self)
        self.prepare_text = version.revert
        self.rules_dict = RulesDict(world=self)
        plugins_fill_rules(self)
        locations.connect_regions(self)
        # locations.cleanup_regions(self.regions)
        self.move_entries, self.type_chart = generate_move_data(self)
        self.species_entries, self.species_entries_by_id = species.generate_species_data(self)
        create_encounter(self)
        plugins_generate_encounters(self)

    def create_item(self, name: str) -> items.PokemonBWItem:
        return items.generate_item(name, self)

    def get_filler_item_name(self) -> str:
        return items.generate_filler(self)

    def create_regions(self) -> None:
        from .plugins.generate import plugins_create_regions

        catchable_species_data, seeable_species_data = locations.create_and_place_event_locations(self)
        locations.create_and_place_locations(self, catchable_species_data, seeable_species_data)
        self.to_be_filled_locations = locations.count_to_be_filled_locations(self.regions)
        plugins_create_regions(self, catchable_species_data)
        locations.temporary_debugging(self)
        self.multiworld.regions.extend(self.regions.values())
        self.catchable_species_data = catchable_species_data

    def create_items(self) -> None:
        from .plugins.generate import plugins_create_items, plugins_create_items_main_only

        item_pool = items.get_main_item_pool(self)
        plugins_create_items_main_only(self, item_pool)
        items.populate_starting_inventory(self, item_pool)
        if len(item_pool) > self.to_be_filled_locations:
            raise Exception(f"Player {self.player_name} has more guaranteed items ({len(item_pool)}) "
                            f"than to-be-filled locations ({self.to_be_filled_locations})."
                            f"Please report this to the devs and provide the yaml used for generating.")
        for _ in range(self.to_be_filled_locations-len(item_pool)):
            item_pool.append(self.create_item(self.get_filler_item_name()))
        items.place_locked_items(self, item_pool)
        plugins_create_items(self, item_pool)
        self.multiworld.itempool.extend(item_pool)

    def extend_hint_information(self, hint_data: dict[int, dict[int, str]]):
        hint_data[self.player] = {}
        locations.extend_species_hints(self, hint_data)

    def collect(self, state: CollectionState | PokemonBWMixin, item: Item) -> bool:
        if item.name[0] == "[" and collect_encounter(self, state, item):
            return True
        return super().collect(state, item)

    def remove(self, state: CollectionState | PokemonBWMixin, item: Item) -> bool:
        if item.name[0] == "[" and remove_encounter(self, state, item):
            return True
        return super().remove(state, item)

    @classmethod
    def stage_pre_output(cls, multiworld: MultiWorld):
        from .data.locations.encounters.regions import region_list

        bw_worlds: tuple[PokemonBWWorld, ...] = multiworld.get_game_worlds(game_name)
        for world in bw_worlds:
            world.method_spheres.extend(() for _ in range(len(region_list)))
            for name, erdata in region_list.items():
                if erdata.inclusion_rule and not erdata.inclusion_rule(world):
                    continue
                world.method_spheres[erdata.file] = ({m: 0 for m in erdata.methods}, ) if not erdata.seasons else (
                    {m: 0 for m in erdata.spring_methods},
                    {m: 0 for m in erdata.summer_methods},
                    {m: 0 for m in erdata.autumn_methods},
                    {m: 0 for m in erdata.winter_methods},
                )
        by_player = {world.player: world for world in bw_worlds}
        current_dist = {world.player: 0 for world in bw_worlds}
        for sphere in multiworld.get_spheres():
            has_any = {world.player: False for world in bw_worlds}
            for loc in sphere:
                if loc.player not in has_any or not loc.item or loc.item.player not in has_any:
                    continue
                has_any[loc.player] = True
                if not loc.item.name.startswith("[Mixin]"):
                    continue
                mdata = by_player[loc.player].mixin_data[loc.item.name[8:]]
                for file, season, m in mdata.methods:
                    by_player[loc.player].method_spheres[file][season][m] = current_dist[loc.player]
                for t_id in mdata.trainer_ids:
                    by_player[loc.player].trainer_spheres[t_id] = current_dist[loc.player]
            for player in has_any:
                current_dist[player] += has_any[player]
        for world in bw_worlds:
            world.max_sphere = current_dist[world.player]

    def generate_output(self, output_directory: str) -> None:
        if self.options.version == "black":
            rom.PokemonBlackPatch(
                path=os.path.join(
                    output_directory,
                    self.multiworld.get_out_file_name_base(self.player) + rom.PokemonBlackPatch.patch_file_ending
                ), world=self, player=self.player, player_name=self.player_name
            ).write()
        elif self.options.version == "white":
            rom.PokemonWhitePatch(
                path=os.path.join(
                    output_directory,
                    self.multiworld.get_out_file_name_base(self.player) + rom.PokemonWhitePatch.patch_file_ending
                ), world=self, player=self.player, player_name=self.player_name
            ).write()
        else:
            rom.PokemonBWDynamicPatch(
                path=os.path.join(
                    output_directory,
                    self.multiworld.get_out_file_name_base(self.player) + rom.PokemonBWDynamicPatch.patch_file_ending
                ), world=self, player=self.player, player_name=self.player_name
            ).write()

    def write_spoiler(self, spoiler_handle: TextIO) -> None:
        from .generate import spoiler

        write_extended = settings.get_settings()["pokemon_bw_settings"]["extended_spoiler"]
        spoiler.write_spoiler_encounter(self, spoiler_handle)
        if write_extended:
            spoiler.write_spoiler_trainer(self, spoiler_handle)
            spoiler.write_spoiler_stats(self, spoiler_handle)
        spoiler.write_spoiler_evolutions(self, spoiler_handle)
        if write_extended:
            spoiler.write_spoiler_levelup_movesets(self, spoiler_handle)
            spoiler.write_spoiler_tm_hm_compat(self, spoiler_handle)
            spoiler.write_spoiler_move_data(self, spoiler_handle)
            spoiler.write_spoiler_type_chart(self, spoiler_handle)

    def part_slot_data(self) -> dict[str, Any]:
        """Earliest to call, plugins get this"""  # though they actually don't need it in this form?
        if self.slot_data_cache is None:
            self.slot_data_cache = {
                "options": {
                    "version": self.options.version.current_key,
                    "goal": self.options.goal.current_key,
                    "randomize_wild_pokemon": self.options.randomize_wild_pokemon.value,
                    "randomize_trainer_pokemon": self.options.randomize_trainer_pokemon.value,
                    "randomize_starter_pokemon": self.options.randomize_starter_pokemon.value,
                    "randomize_static_pokemon": self.options.randomize_static_pokemon.value,
                    "randomize_gift_pokemon": self.options.randomize_gift_pokemon.value,
                    "randomize_legendary_pokemon": self.options.randomize_legendary_pokemon.value,
                    "pokemon_randomization_adjustments": self.options.pokemon_randomization_adjustments.value,
                    "encounter_plando": self.options.encounter_plando.to_slot_data(),
                    "wild_randomization_blacklist": self.options.wild_randomization_blacklist.value,
                    "trainer_randomization_blacklist": self.options.trainer_randomization_blacklist.value,
                    "randomize_base_stats": self.options.randomize_base_stats.value,
                    "randomize_evolutions": self.options.randomize_evolutions.value,
                    "randomize_types": self.options.randomize_types.value,
                    "randomize_level_up_movesets": self.options.randomize_level_up_movesets.value,
                    "randomize_tm_hm_compatibility": self.options.randomize_tm_hm_compatibility.value,
                    "randomize_catch_rates": self.options.randomize_catch_rates.value,
                    "randomize_egg_groups": self.options.randomize_egg_groups.value,
                    "randomize_egg_species": self.options.randomize_egg_species.value,
                    "stats_randomization_adjustments": self.options.stats_randomization_adjustments.value,
                    "stats_plando": self.options.stats_plando.to_slot_data(),
                    "randomize_move_data": self.options.randomize_move_data.value,
                    "randomize_type_chart": self.options.randomize_type_chart.value,
                    "move_data_randomization_adjustments": self.options.move_data_randomization_adjustments.value,
                    "move_data_plando": self.options.move_data_plando.to_slot_data(),
                    "randomize_overworld_items": self.options.randomize_overworld_items.current_key,
                    "randomize_hidden_items": self.options.randomize_hidden_items.current_key,
                    "shuffle_badges": self.options.shuffle_badges.current_key,
                    "shuffle_tm_hm": self.options.shuffle_tm_hm.current_key,
                    "dexsanity": self.options.dexsanity.value,
                    "dexcountsanity": self.options.dexcountsanity.value,
                    "seensanity": self.options.seensanity.value,
                    "seencountsanity": self.options.seencountsanity.value,
                    "formsanity": self.options.formsanity.value,
                    "formcountsanity": self.options.formcountsanity.value,
                    "gendersanity": self.options.gendersanity.value,
                    "gendercountsanity": self.options.gendercountsanity.value,
                    "shinysanity": self.options.shinysanity.value,
                    "shinycountsanity": self.options.shinycountsanity.value,
                    "shinyformsanity": self.options.shinyformsanity.value,
                    "shinyformcountsanity": self.options.shinyformcountsanity.value,
                    "shinygendersanity": self.options.shinygendersanity.value,
                    "shinygendercountsanity": self.options.shinygendercountsanity.value,
                    "gendercountmode": self.options.gendercountmode.current_key,
                    "modify_fly_unlocks": self.options.modify_fly_unlocks.value,
                    "season_control": self.options.season_control.current_key,
                    "adjust_levels": self.options.adjust_levels.value,
                    "modify_levels": self.options.modify_levels.value,
                    "modify_encounter_rates": self.options.modify_encounter_rates.value,  # value instead of current_key property because of plando
                    "exp_multiplier": self.options.exp_multiplier.value,
                    "all_pokemon_seen": self.options.all_pokemon_seen.value,
                    "replace_evo_methods": self.options.replace_evo_methods.value,
                    "b2w2_backport": self.options.b2w2_backport.value,
                    "master_ball_seller": self.options.master_ball_seller.value,
                    "decrease_trainer_eyesight": self.options.decrease_trainer_eyesight.value,
                    "death_link": self.options.death_link.value,
                    "modify_item_pool": self.options.modify_item_pool.value,
                    "modify_logic": self.options.modify_logic.value,
                    "filler_items_blacklist": self.options.filler_items_blacklist.value,
                    "funny_dialog": self.options.funny_dialog.current_key,
                    "text_plando": self.options.text_plando.to_slot_data(),
                    "plugin_options": self.options.plugin_options.value,
                    "reusable_tms": self.options.reusable_tms.current_key,
                },
                "seed": self.seed,
            }
        return self.slot_data_cache

    def extended_slot_data(self) -> dict[str, Any]:
        """
        Only call in patching, various values are initialized only late in generation,
        but tracker stuff is not needed in patch files
        """
        slot = self.wild_encounter[14, 0, 0]
        part = self.part_slot_data()
        if "master_ball_seller_cost" not in part:
            part |= {
                "master_ball_seller_cost": self.master_ball_seller_cost,
                "studio_castelia_type": self.studio_castelia_type,
                "driftveil_random_move_id": self.driftveil_random_move_id,
                "other_locations_species": self.other_locations_species,
                "disallowed_all_seen": self.disallowed_all_seen,
                "disallowed_all_seen_male": self.disallowed_all_seen_male,
                "disallowed_all_seen_female": self.disallowed_all_seen_female,
                "disallowed_all_seen_forms": self.disallowed_all_seen_forms,
                "starting_season": self.starting_season,
                "relic_castle_roadblock": (slot.species_id[0], slot.max_level),
                "special_fly_unlocks": self.special_fly_unlocks,
            }
        return part

    def fill_slot_data(self) -> Mapping[str, Any]:
        from .data import version
        from .generate.encounter.wild import organize_by_method, organize_trades
        from .generate.pokemon.evolutions import organize_for_tracker as organize_evos
        from .generate.encounter.trainers import organize_for_tracker as organize_trainers

        slot_data = self.extended_slot_data().copy()
        slot_data["options"] = slot_data["options"].copy()
        slot_data["options"]["text_plando"] = []
        slot_data["options"]["plugin_options"] = {}

        return self.extended_slot_data() | {
            # Needed for UT
            "ut_compatibility": version.ut(),
            # Needed for PopTracker
            "encounter_by_method": organize_by_method(self),
            "trade_data": organize_trades(self),
            "level_by_region": self.level_by_region,
            "tracker_evolutions": organize_evos(self),
            "all_dexsanity_numbers": self.dexsanity_numbers,
            "trainer_teams": organize_trainers(self),
        }

    @staticmethod
    def interpret_slot_data(slot_data: dict[str, Any]) -> dict[str, Any]:
        """Helper function for Universal Tracker"""
        return slot_data
