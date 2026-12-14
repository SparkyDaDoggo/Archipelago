from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ... import PokemonBWWorld
    from .. import SpeciesEntry


def populate(world: "PokemonBWWorld", catchable_species_data: dict[str, "SpeciesEntry"]) -> None:

    for species_name, data in catchable_species_data.items():
        moveset = data.tm_hm_moves.tm_hm_moves
        if "HM01" in moveset:
            world.cut_species.add((data.dex_number, data.form))
        if "HM02" in moveset:
            world.fly_species.add((data.dex_number, data.form))
        if "HM03" in moveset:
            world.surf_species.add((data.dex_number, data.form))
        if "HM04" in moveset:
            world.strength_species.add((data.dex_number, data.form))
        if "HM05" in moveset:
            world.waterfall_species.add((data.dex_number, data.form))
        if "HM06" in moveset:
            world.dive_species.add((data.dex_number, data.form))
        if "TM70" in moveset:
            world.flash_species.add((data.dex_number, data.form))
        if "Fighting" in data.types:
            world.fighting_type_species.add((data.dex_number, data.form))
        if world.studio_castelia_type in data.types:
            world.studio_castelia_type_species.add((data.dex_number, data.form))
