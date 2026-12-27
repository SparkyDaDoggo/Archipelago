from typing import TYPE_CHECKING

from ...items import PokemonBWItem

if TYPE_CHECKING:
    from ... import PokemonBWWorld


def generate_default(world: "PokemonBWWorld") -> list[PokemonBWItem]:
    from ...data.items.fly_unlocks import table, special

    opt = world.options.modify_fly_unlocks
    version = world.options.version

    unlocks = list(table)
    if version == "black":
        unlocks.append("Fly Unlock (Black City)")
    elif version == "white":
        unlocks.append("Fly Unlock (White Forest)")
    else:
        unlocks.append("Fly Unlock (Black City/White Forest)")
    if opt.is_include_victory_road:
        unlocks.append("Fly Unlock (Victory Road)")
    if opt.is_include_pokemon_league:
        unlocks.append("Fly Unlock (Pokémon League)")

    free_unlock = None if not opt.is_free_unlock else world.random.choice(unlocks)
    map_unlock = None if not opt.is_town_map_unlock else world.random.choice(unlocks)
    world.special_fly_unlocks = free_unlock, map_unlock

    if not opt.is_randomize:
        return []

    return [
        PokemonBWItem(name, (data := (table if name in table else special)[name]).classification(world, name),
                      data.item_id, world.player)
        for name in unlocks
    ]
