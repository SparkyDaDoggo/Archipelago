from typing import TYPE_CHECKING

from ...locations import PokemonBWLocation
from BaseClasses import Region
from ...items import PokemonBWItem
from .. import SpeciesEntry

if TYPE_CHECKING:
    from ... import PokemonBWWorld


def create(world: "PokemonBWWorld") -> dict[str, "SpeciesEntry"]:
    from ...data.locations.encounters.static import legendary

    catchable_species_data: dict[str, "SpeciesEntry"] = {}
    is_dynamic = world.options.version == "dynamic"

    if world.options.modify_logic.is_consider_static:
        for name, data in world.static_encounter.items():
            if not ((data.inclusion_rule is None) or data.inclusion_rule(world)):
                continue
            if is_dynamic and data.different_vanilla and not (
                name in legendary and world.options.randomize_legendary_pokemon.is_randomize
            ):
                continue
            r: "Region" = world.regions[data.encounter_region]
            r.add_event("[Static] " + name, f"[Species] {data.species_id[0]} {data.species_id[1]}",
                        world.rules_dict.get_or_add(data.access_rule), PokemonBWLocation, PokemonBWItem, False)
            species_data: "SpeciesEntry" = world.species_entries_by_id[data.species_id]
            catchable_species_data[species_data.species_name] = species_data
    return catchable_species_data
