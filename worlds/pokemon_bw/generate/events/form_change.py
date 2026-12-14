from typing import TYPE_CHECKING

from ...locations import PokemonBWLocation
from ...items import PokemonBWItem

if TYPE_CHECKING:
    from ... import PokemonBWWorld
    from .. import SpeciesEntry


def create(world: "PokemonBWWorld", catchable_species_data: dict[str, "SpeciesEntry"]) -> None:

    if not world.options.modify_logic.is_consider_form_change:
        return

    # Only some certain Pokémon because it's complicated and I didn't want to make this
    # Reasons for not doing...
    #   Castform and Cherrim: Having a reliable way to change weather is too complex
    #   Burmy: Checking for access to needed maps will become too complex for door shuffling
    #   Giratina: Requires Griseous Orb to be repeatedly obtainable, maybe I'll add that later
    #   Darmanitan: Requires repeatable access to Darmanitans with hidden ability
    #   Meloetta: Not possible in BW according to PokéWiki

    seasons = (("Spring", 0), ("Summer", 1), ("Autumn", 2), ("Winter", 3))
    for pokemon, dex in (("Deerling", 585), ("Sawsbuck", 586)):
        forms = tuple(f"{pokemon} ({season})" for season, _ in seasons)
        if (
            any(form in catchable_species_data for form in forms) and
            world.options.season_control != "vanilla"
        ):
            region = world.regions["Nimbasa City"]
            for season, form in seasons:
                if world.options.season_control == "randomized":
                    rule = lambda state: state.has(season, world.player) and state.pokemon_bw_encounters[world.player].catch(dex)
                else:
                    rule = lambda state: state.pokemon_bw_encounters[world.player].catch(dex)
                region.add_event("[FormChng] " + pokemon + " in " + season, f"[Species] {dex} {form}", rule, PokemonBWLocation, PokemonBWItem, False)

    rotom_machines = ("Heat", "Wash", "Frost", "Fan", "Mow", "Default")
    rotom_forms = (*(f"Rotom ({machine})" for machine in rotom_machines[:5]), "Rotom")
    if any(form in catchable_species_data for form in rotom_forms):
        region = world.regions["Shopping Mall Nine Back Room"]
        region.add_event("[FormChng] Rotom", "[Species] 479 0, 479 1, 479 2, 479 3, 479 4, 479 5",
                         lambda state: state.pokemon_bw_encounters[world.player].catch(479),
                         PokemonBWLocation, PokemonBWItem, False)

    deoxys_appends = ("Attack", "Defense", "Speed", "Default")
    deoxys_forms = (*(f"Deoxys ({append})" for append in deoxys_appends[:3]), "Deoxys")
    if any(form in catchable_species_data for form in deoxys_forms):
        region = world.regions["Nacrene Museum"]
        region.add_event("[FormChng] Deoxys", "[Species] 386 0, 386 1, 386 2, 386 3",
                         lambda state: state.pokemon_bw_encounters[world.player].catch(386),
                         PokemonBWLocation, PokemonBWItem, False)

    if "Shaymin" in catchable_species_data or "Shaymin (Sky)" in catchable_species_data:
        region = world.regions["Pokédex"]
        region.add_event("[FormChng] Shaymin", "[Species] 492 0, 492 1",
                         lambda state: state.pokemon_bw_encounters[world.player].catch(492),
                         PokemonBWLocation, PokemonBWItem, False)

    # TODO add Burmy form change by using mixin with a new attribute environment that is set by all wild methods and trainers
    # TODO add Griseous Orb to some seller and add Giratina form change
