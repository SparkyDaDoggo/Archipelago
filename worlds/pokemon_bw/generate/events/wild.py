from typing import TYPE_CHECKING

from ...locations import PokemonBWLocation
from ...items import PokemonBWItem
from ...data import AndExtRules as AND
from ... import EncounterMixinData

if TYPE_CHECKING:
    from ... import PokemonBWWorld
    from .. import SpeciesEntry


def create(world: "PokemonBWWorld") -> dict[str, "SpeciesEntry"]:
    from ...data.locations import rules
    from ...data.locations.encounters.regions import region_list as enc_regions

    catchable_species_data: dict[str, "SpeciesEntry"] = {}
    is_changeable_seasons = rules.changeable_seasons(world)
    is_dynamic = world.options.version == "dynamic"
    by_season = {
        "Spring": rules.can_set_spring,
        "Summer": rules.can_set_summer,
        "Autumn": rules.can_set_autumn,
        "Winter": rules.can_set_winter,
    }

    for data in world.wild_encounter.values():
        r = world.regions[data.region]
        mixin_name = data.region
        method = data.file_index[0], data.file_index[1], data.encounter_region[2]
        current_rule = []
        if data.encounter_region[1]:
            mixin_name += " - " + data.encounter_region[1]
            current_rule.append(by_season[data.encounter_region[1]])
        if data.encounter_region[2] not in ("G", "DG"):
            mixin_name += " - " + data.encounter_region[2]
            if "S" in data.encounter_region[2]:
                current_rule.append(rules.can_use_surf)
            if "F" in data.encounter_region[2]:
                current_rule.append(rules.can_fish)
            if "R" in data.encounter_region[2]:
                current_rule.append(rules.has_trio_badge)
        if mixin_name not in world.mixin_data:
            world.mixin_data[mixin_name] = mixin = EncounterMixinData()
            mixin.methods.append(method)
            r.add_event("[Region] " + mixin_name,
                        "[Mixin] " + mixin_name, world.rules_dict.get_or_add(AND(*current_rule)),
                        PokemonBWLocation, PokemonBWItem, False)
        else:
            mixin = world.mixin_data[mixin_name]
            if method not in mixin.methods:
                mixin.methods.append(method)
        level = (data.min_level + data.max_level) // 2
        if level > mixin.max_lvl:
            mixin.max_lvl = level
        if not is_changeable_seasons and data.encounter_region[1]:
            pass
        elif is_dynamic and data.different_vanilla and not data.write & 2:
            pass
        elif enc_regions[data.encounter_region[0]].is_bw2 and data.different_vanilla and not data.write & 2:
            pass
        else:
            species_data = world.species_entries_by_id[data.species_id]
            if data.species_id not in mixin.wild:
                mixin.wild.append(data.species_id)
            catchable_species_data[species_data.species_name] = species_data

    return catchable_species_data
