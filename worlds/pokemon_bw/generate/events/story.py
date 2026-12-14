from typing import TYPE_CHECKING

from ...locations import PokemonBWLocation
from BaseClasses import ItemClassification
from ...items import PokemonBWItem

if TYPE_CHECKING:
    from ... import PokemonBWWorld


def create(world: "PokemonBWWorld") -> None:
    from ...data.locations.story_events import table

    for data in table:
        if data.inclusion_rule and not data.inclusion_rule(world):
            continue
        name = "[Event] " + data.name
        world.regions[data.region].add_event(name, name, world.rules_dict.get_or_add(data.access_rule),
                                             PokemonBWLocation, PokemonBWItem, False)
