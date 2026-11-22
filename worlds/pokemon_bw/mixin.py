from typing import Self, TYPE_CHECKING

from BaseClasses import MultiWorld, CollectionState, Item
from worlds.AutoWorld import LogicMixin
from .data.version.game import name as game_name

if TYPE_CHECKING:
    from . import PokemonBWWorld


class EncounterMixinData:

    def __init__(self):
        self.max_lvl = 1
        self.wild: list[str] = []
        self.trainer: list[tuple[str, int]] = []


class EncounterMixin:

    def __init__(self):
        from .data.pokemon.species import by_name

        self.lvl = [0] * 21
        self.wild: dict[str, int] = {spec: 0 for spec in by_name}
        self.trainer: dict[str, list[int]] = {spec: [0, 0] for spec in by_name}

    def copy(self) -> Self:
        ret = EncounterMixin()
        ret.lvl = self.lvl.copy()
        ret.wild = self.wild.copy()
        ret.trainer = {spec: genders.copy() for spec, genders in self.trainer.items()}
        return ret


class PokemonBWMixin(LogicMixin):
    pokemon_bw_encounters: dict[str, dict[int, EncounterMixin]]
    pokemon_bw_lvl: dict[str, dict[int, list[int]]]

    def init_mixin(self, multiworld: MultiWorld) -> None:
        if hasattr(self, "pokemon_bw_encounters") and isinstance(self.pokemon_bw_encounters, dict):
            self.pokemon_bw_encounters[game_name] = {player: EncounterMixin() for player in multiworld.get_game_players(game_name)}
        else:
            self.pokemon_bw_encounters = {game_name: {player: EncounterMixin() for player in multiworld.get_game_players(game_name)}}

    def copy_mixin(self, new_state: CollectionState | Self) -> CollectionState:
        mixin_per_player = self.pokemon_bw_encounters[game_name]
        if hasattr(new_state, "pokemon_bw_encounters") and isinstance(new_state.pokemon_bw_encounters, dict):
            new_state.pokemon_bw_encounters[game_name] = {player: mixin.copy() for player, mixin in mixin_per_player.items()}
        else:
            new_state.pokemon_bw_encounters = {game_name: {player: mixin.copy() for player, mixin in mixin_per_player.items()}}
        return new_state


def collect(world: "PokemonBWWorld", state: CollectionState | PokemonBWMixin, item: Item):
    mixin = state.pokemon_bw_encounters[game_name][world.player]
    if item.name.startswith("[Region]"):  # "[Region] Nuvema Town"
        data = world.regions_mixin[item.name[9:]]
        mixin.lvl[data.max_lvl // 5] += 1
        for spec in data.wild:
            mixin.wild[spec] += 1
        for spec, gender in data.trainer:
            mixin.trainer[spec][gender] += 1
    elif item.name.startswith("[Species]"):  # "[Species] Bulbasaur"
        mixin.wild[item.name[10:]] += 1
    elif item.name.startswith("[Species+]"):  # "[Species+] Bulbasaur, Squirtle, Deerling (Winter)"
        for spec in item.name[11:].split(", "):
            mixin.wild[spec] += 1
    else:
        raise ValueError(item.name)


def remove(world: "PokemonBWWorld", state: CollectionState | PokemonBWMixin, item: Item):
    mixin = state.pokemon_bw_encounters[game_name][world.player]
    if item.name.startswith("[Region]"):  # "[Region] Nuvema Town"
        data = world.regions_mixin[item.name[9:]]
        mixin.lvl[data.max_lvl // 5] -= 1
        for spec in data.wild:
            mixin.wild[spec] -= 1
        for spec, gender in data.trainer:
            mixin.trainer[spec][gender] -= 1
    elif item.name.startswith("[Species]"):  # "[Species] Bulbasaur"
        mixin.wild[item.name[10:]] -= 1
    elif item.name.startswith("[Species+]"):  # "[Species+] Bulbasaur, Squirtle, Deerling (Winter)"
        for spec in item.name[11:].split(", "):
            mixin.wild[spec] -= 1
    else:
        raise ValueError(item.name)
