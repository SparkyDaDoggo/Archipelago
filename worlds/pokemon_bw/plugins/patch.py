import logging
from traceback import format_exc
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..rom import PokemonBWPatch
    from ..ndspy.rom import NintendoDSRom


def popup(error: Exception, plugin_name: str, hook: str):
    message = (f"Following error appeared during {hook} in {plugin_name}:\n\n" +
               format_exc() +
               f"\n\nThe affected plugin might have only partially been applied.\n"
               "Click OK to continue or CANCEL to abort multiworld generation.")
    try:
        import ctypes
        if ctypes.windll.user32.MessageBoxW(0, message, "Warning", 1) == 2:
            raise Exception("Patching was aborted by the user after a plugin threw an error")
        logging.warning(message)
    except ImportError:
        raise error


def plugins_patch(patch_instance: "PokemonBWPatch", rom: "NintendoDSRom", files_dump: dict[str, bytes | bytearray]):
    from . import load_plugins, patching_done
    from ..ndspy.code import codeCompression

    plugins = load_plugins(patch_instance=patch_instance)
    narcs, ov_arrays = {}, {}
    ov_table = rom.loadArm9Overlays()
    arm7 = bytearray(rom.arm7)
    arm9 = bytearray(codeCompression.decompress(rom.arm9))
    files_dump["arm7"] = arm7
    files_dump["arm9"] = arm9

    for plugin in plugins:
        try:
            plugin.patching_prepare(rom, files_dump, narcs, ov_table, ov_arrays, arm7, arm9)
        except Exception as e:
            popup(e, plugin.name, "patch plugin preparation")

    for plugin in plugins:
        try:
            plugin.patch()
        except Exception as e:
            popup(e, plugin.name, "patch plugin processing")

    try:
        patching_done(rom, narcs, ov_table, ov_arrays, arm7, arm9)
    except Exception as e:
        popup(e, "all plugins", "patch plugin finalization")
