import logging
from typing import TYPE_CHECKING
from zipfile import ZipFile
from traceback import format_exc

if TYPE_CHECKING:
    from .. import PokemonBWWorld
    from ..items import PokemonBWItem
    from ..generate import SpeciesEntry


def popup(error: Exception, plugin_name: str, hook: str):
    message = (f"Following error appeared during {hook} in {plugin_name}:\n\n" +
               format_exc() +
               f"\n\nThe affected plugin might have only partially been applied.\n"
               "Click OK to continue or CANCEL to abort multiworld generation.")
    try:
        import ctypes
        if ctypes.windll.user32.MessageBoxW(0, message, "Warning", 1) == 2:
            raise Exception("Multiworld generation was aborted by the user after a plugin threw an error")
        logging.warning(message)
    except ImportError:
        raise error


def plugins_generate_early(world: "PokemonBWWorld"):
    for plugin in world.plugins:
        try:
            plugin.generate_early()
        except Exception as e:
            popup(e, plugin.name, "generate_early")


def plugins_fill_rules(world: "PokemonBWWorld"):
    for plugin in world.plugins:
        try:
            plugin.fill_rules()
        except Exception as e:
            popup(e, plugin.name, "fill_rules")


def plugins_generate_encounters(world: "PokemonBWWorld"):
    for plugin in world.plugins:
        try:
            plugin.generate_encounter()
        except Exception as e:
            popup(e, plugin.name, "generate_encounters")


def plugins_create_items_main_only(world: "PokemonBWWorld", item_pool: list["PokemonBWItem"]):
    for plugin in world.plugins:
        try:
            plugin.create_items_main_only(item_pool)
        except Exception as e:
            popup(e, plugin.name, "create_items_main_only")


def plugins_create_items(world: "PokemonBWWorld", item_pool: list["PokemonBWItem"]):
    for plugin in world.plugins:
        try:
            plugin.create_items(item_pool)
        except Exception as e:
            popup(e, plugin.name, "create_items")


def plugins_create_regions(world: "PokemonBWWorld", catchable_species_data: dict[str, "SpeciesEntry"]):
    for plugin in world.plugins:
        try:
            plugin.create_regions(catchable_species_data)
        except Exception as e:
            popup(e, plugin.name, "create_regions")


def plugins_write_patch(world: "PokemonBWWorld", opened_zipfile: ZipFile):
    for plugin in world.plugins:
        try:
            plugin.write_patch(opened_zipfile)
        except Exception as e:
            popup(e, plugin.name, "write_patch")
