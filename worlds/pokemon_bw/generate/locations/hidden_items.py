from typing import TYPE_CHECKING

from ...locations import PokemonBWLocation
from ...data import AccessRule, AndExtRules as AND

if TYPE_CHECKING:
    from ... import PokemonBWWorld
    from BaseClasses import Region


def lookup(domain: int) -> dict[str, int]:
    from ...data.locations.ingame_items.hidden_items import table, seasonal

    return {name: data.flag_id + domain for tab in (table, seasonal) for name, data in tab.items()}


def create(world: "PokemonBWWorld") -> None:
    from ...data.locations.ingame_items.hidden_items import table, seasonal

    opt = world.options.randomize_hidden_items
    season = world.options.season_control
    dowsing_machine_rule: "AccessRule" = lambda state: state.has_any(("Dowsing Machine", "Out of logic"), world.player)
    need_dowsing = (world.options.randomize_hidden_items == "soft_require_dowsing_mchn" or
                    world.options.randomize_hidden_items == "force_require_dowsing_mchn")
    items = [""] * 177

    if opt == "shuffle":
        local_tables = [table, seasonal]
        loc_tables = []
    elif season == "vanilla":
        local_tables = [seasonal]
        loc_tables = [table]
    else:
        local_tables = []
        loc_tables = [table, seasonal]

    for tab in local_tables:
        for name, data in tab.items():
            items[(data.flag_id - 900) if 900 <= data.flag_id < 1100 else data.scrip_id] = world.get_filler_item_name()
    world.disabled_hidden_items = items

    for tab in loc_tables:
        for name, data in tab.items():
            if data.inclusion_rule is None or data.inclusion_rule(world):
                r: "Region" = world.regions[data.region]
                l: PokemonBWLocation = PokemonBWLocation(world.player, name, world.location_name_to_id[name], r)
                l.progress_type = data.progress_type(world)
                if need_dowsing:
                    if data.rule is not None:
                        l.access_rule = world.rules_dict.get_or_add(AND(data.rule, dowsing_machine_rule))
                    else:
                        l.access_rule = dowsing_machine_rule
                else:
                    if data.rule is not None:
                        l.access_rule = world.rules_dict.get_or_add(data.rule)
                r.locations.append(l)
