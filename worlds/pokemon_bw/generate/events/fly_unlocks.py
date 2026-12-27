from typing import TYPE_CHECKING

from ...locations import PokemonBWLocation
from ...items import PokemonBWItem

if TYPE_CHECKING:
    from ... import PokemonBWWorld


def create(world: "PokemonBWWorld"):
    from ...data.locations.rules import fly_relevant
    from ...data.locations.regions import region_list

    if fly_relevant(world):
        disable = world.options.modify_fly_unlocks.is_disable_unlock_at_visit
        for name, data in region_list.items():
            if data.allow_fly:
                (reg := world.regions[name]).add_event("[Airspace access] " + name, "[Event] Airspace access", None,
                                                       PokemonBWLocation, PokemonBWItem, False)
                if not disable and data.fly_unlock:
                    if isinstance(data.fly_unlock, str):
                        reg.add_event("[Fly unlock] " + name, f"Fly Unlock ({data.fly_unlock})", None,
                                      PokemonBWLocation, PokemonBWItem, False)
                    else:
                        reg.add_event("[Fly unlock] " + name + " #1", f"Fly Unlock ({data.fly_unlock[0]})", None,
                                      PokemonBWLocation, PokemonBWItem, False)
                        reg.add_event("[Fly unlock] " + name + " #2", f"Fly Unlock ({data.fly_unlock[1]})", None,
                                      PokemonBWLocation, PokemonBWItem, False)
