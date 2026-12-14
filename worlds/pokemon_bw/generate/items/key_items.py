from typing import TYPE_CHECKING, ChainMap

from ...data import ItemData
from ...items import PokemonBWItem

if TYPE_CHECKING:
    from ... import PokemonBWWorld


def generate_default(world: "PokemonBWWorld") -> list[PokemonBWItem]:
    from ...data.items.key_items import progression, vanilla, useless, special
    from ...data.items.medicine import important as med_important
    from ...data.items.main_items import fossils

    opt = world.options

    items = [
        PokemonBWItem(name, data.classification(world, name), data.item_id, world.player)
        for name, data in ChainMap[str, ItemData](progression, vanilla, med_important, fossils).items()
    ]

    if opt.modify_item_pool.is_useless_key_items:
        items += [
            PokemonBWItem(name, data.classification(world, name), data.item_id, world.player)
            for name, data in useless.items() if name not in world.options.filler_items_blacklist
        ]

    specials = ["Xtransceiver (Blue)"]
    if opt.version == "black":
        specials.append("Light Stone")
    elif opt.version == "white":
        specials.append("Dark Stone")
    else:
        if "Light Stone" in opt.start_inventory_from_pool:
            specials.append("Light Stone")
        elif "Dark Stone" in opt.start_inventory_from_pool:
            specials.append("Dark Stone")
        else:
            specials.append(world.random.choice(("Light Stone", "Dark Stone")))
    for name in specials:
        data = special[name]
        items.append(PokemonBWItem(name, data.classification(world, name), data.item_id, world.player))

    return items
