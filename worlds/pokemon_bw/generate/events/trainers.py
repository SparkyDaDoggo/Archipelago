from typing import TYPE_CHECKING

from ...data import TrainerData
from ...locations import PokemonBWLocation
from ...items import PokemonBWItem
from ...mixin import EncounterMixinData

if TYPE_CHECKING:
    from ... import PokemonBWWorld
    from BaseClasses import Region
    from .. import SpeciesEntry, TrainerPokemonEntry


def calc_poke_gender(trainer: TrainerData, trainer_poke: "TrainerPokemonEntry", spec: "SpeciesEntry") -> int:
    if spec.gender_ratio == 254:
        return 1
    if spec.gender_ratio == 255:
        return 2
    if spec.gender_ratio == 0:
        return 0
    if trainer_poke.gender:
        return (spec.gender_ratio + (2 if trainer_poke.gender == 1 else -2)) % 255 < spec.gender_ratio
    return (120 if trainer.gender else 136) < spec.gender_ratio


def create(world: "PokemonBWWorld") -> dict[tuple[str, int], "SpeciesEntry"]:
    from ...data.trainers.data import table

    seeable_species_data: dict[tuple[str, int], "SpeciesEntry"] = {}

    if world.options.modify_logic.is_consider_trainers:
        for data in world.trainer_teams:
            trainer = table[data.trainer_id - 1]
            r: "Region" = world.regions[trainer.region]
            species_data: "SpeciesEntry" = world.species_entries[data.species]
            if trainer.access_rule:
                mixin_name = f"Trainer {trainer.id}"
                loc_name = f"[Trainer] #{trainer.id} {trainer.trainer_class} {trainer.name}"
            else:
                mixin_name = trainer.region
                loc_name = f"[Region] {trainer.region}"
            if mixin_name not in world.mixin_data:
                world.mixin_data[mixin_name] = mixin = EncounterMixinData()
                mixin.trainer_ids.append(trainer.id)
                r.add_event(loc_name, "[Mixin] " + mixin_name, world.rules_dict.get_or_add(trainer.access_rule),
                            PokemonBWLocation, PokemonBWItem, False)
            else:
                mixin = world.mixin_data[mixin_name]
                if trainer.id not in mixin.trainer_ids:
                    mixin.trainer_ids.append(trainer.id)
            if not trainer.logic_inc_rule or trainer.logic_inc_rule(world):
                gender = calc_poke_gender(trainer, data, species_data)
                mixin.trainer.append((species_data.dex_number, gender, species_data.form))
                if data.level > mixin.max_lvl:
                    mixin.max_lvl = data.level
                seeable_species_data[data.species, gender] = species_data

    hof = "Hall of Fame"
    if hof not in world.mixin_data:
        world.mixin_data[hof] = mixin = EncounterMixinData()
        mixin.max_lvl = 100
        world.regions[hof].add_event("[Region] Hall of Fame", "[Mixin] Hall of Fame", None,
                                     PokemonBWLocation, PokemonBWItem, False)
    else:
        world.mixin_data["[Region] Hall of Fame"].max_lvl = 100

    zorua = world.species_entries["Zorua"]
    zorua_gender = 2 if zorua.gender_ratio == 255 else int(128 < zorua.gender_ratio)
    world.regions["Castelia City Castelia Street East Building 1F"].add_event(
        "[Event] Get shown a Zorua", f"[Species] 570 {zorua_gender} 0",
        location_type=PokemonBWLocation, item_type=PokemonBWItem, show_in_spoiler=False
    )
    seeable_species_data["Zorua", zorua_gender] = zorua

    return seeable_species_data
