from typing import TYPE_CHECKING

from ...locations import PokemonBWLocation

if TYPE_CHECKING:
    from ... import PokemonBWWorld
    from ...data import FlagLocationData
    from BaseClasses import Region


def lookup(domain: int) -> dict[str, int]:
    from ...data.locations.ingame_items.overworld_items import table, abyssal_ruins, seasonal

    return {
        name: data.flag_id + domain for tab in (table, abyssal_ruins, seasonal) for name, data in tab.items()
    }


def create(world: "PokemonBWWorld") -> None:
    from ...data.locations.ingame_items.overworld_items import table, abyssal_ruins, seasonal
    from ...data.items.main_items import min_once

    opt = world.options.randomize_overworld_items
    season = world.options.season_control
    if opt == "shuffle":
        items = list(min_once)
        items += (world.get_filler_item_name() for _ in range(276 - len(items)))
        world.random.shuffle(items)
        world.disabled_ow_items = items[:51] + [""] * 30 + items[51:]
    else:
        loc_tables = [table]
        local_tables: list[dict[str, "FlagLocationData"]] = []
        (local_tables if opt == "no_abyssal_ruins" else loc_tables).append(abyssal_ruins)
        (local_tables if season == "vanilla" else loc_tables).append(seasonal)

        for tab in loc_tables:
            for name, data in tab.items():
                if data.inclusion_rule is None or data.inclusion_rule(world):
                    r: "Region" = world.regions[data.region]
                    l: PokemonBWLocation = PokemonBWLocation(world.player, name, world.location_name_to_id[name], r)
                    l.progress_type = data.progress_type(world)
                    if data.rule is not None:
                        l.access_rule = world.rules_dict.get_or_add(data.rule)
                    r.locations.append(l)

        disabled = [""] * 306
        for tab in local_tables:
            for data in tab.values():
                disabled[data.scrip_id] = world.get_filler_item_name()
        world.disabled_ow_items = disabled
