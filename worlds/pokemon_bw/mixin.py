from typing import Self, TYPE_CHECKING, Iterable

from BaseClasses import MultiWorld, CollectionState, Item
from worlds.AutoWorld import LogicMixin
from .data.version.game import name as game_name

if TYPE_CHECKING:
    from . import PokemonBWWorld


class EncounterMixinData:

    def __init__(self):
        self.max_lvl = 1
        self.wild: list[tuple[int, int]] = []
        self.trainer: list[tuple[int, int, int]] = []


class EncounterMixin:

    class Forms(list[int]):

        def __init__(self, seq: Iterable | int = ()):
            if isinstance(seq, int):
                seq = (0, ) * seq
            super().__init__(seq)

        def __setitem__(self, key: int, value: int):
            if len(self) < key + 1:
                self.extend(0 for _ in range(key + 1 - len(self)))
            super().__setitem__(key, value)

        def __getitem__(self, key: int) -> int:
            if len(self) < key + 1:
                return 0
            return super().__getitem__(key)

    def __init__(self):
        self.lvl = [0] * 21
        self.wild: list[EncounterMixin.Forms] = [EncounterMixin.Forms(1) for _ in range(650)]
        self.trainer: list[tuple[EncounterMixin.Forms, EncounterMixin.Forms]] = [
            (EncounterMixin.Forms(1), EncounterMixin.Forms(1)) for _ in range(650)
        ]

    def copy(self) -> Self:
        ret = EncounterMixin()
        ret.lvl = self.lvl.copy()
        ret.wild = [forms.copy() for forms in self.wild]
        ret.trainer = [(forms_m.copy(), forms_f.copy()) for forms_m, forms_f in self.trainer]
        return ret


class PokemonBWMixin(LogicMixin):
    pokemon_bw_encounters: dict[int, EncounterMixin]
    pokemon_bw_lvl: dict[int, list[int]]

    def init_mixin(self, multiworld: MultiWorld) -> None:
        if not hasattr(self, "pokemon_bw_encounters") or not isinstance(self.pokemon_bw_encounters, dict):
            self.pokemon_bw_encounters = {}
        self.pokemon_bw_encounters |= {player: EncounterMixin() for player in multiworld.get_game_players(game_name)}

    def copy_mixin(self, new_state: CollectionState | Self) -> CollectionState:
        if not hasattr(new_state, "pokemon_bw_encounters") or not isinstance(new_state.pokemon_bw_encounters, dict):
            new_state.pokemon_bw_encounters = {}
        if hasattr(self, "pokemon_bw_encounters") and isinstance(self.pokemon_bw_encounters, dict):
            new_state.pokemon_bw_encounters |= {player: mixin.copy() for player, mixin in self.pokemon_bw_encounters.items()}
        else:
            # Since CollectionState is extended with all mixins, self should have a multiworld instance
            multiworld = getattr(self, "multiworld")
            new_state.pokemon_bw_encounters |= {player: EncounterMixin() for player in multiworld.get_game_players(game_name)}
        return new_state


def collect_encounter(world: "PokemonBWWorld", state: CollectionState | PokemonBWMixin, item: Item):
    mixin = state.pokemon_bw_encounters[world.player]
    if item.name.startswith("[Region]"):  # "[Region] Nuvema Town"
        data = world.regions_mixin[item.name[9:]]
        mixin.lvl[data.max_lvl // 5] += 1
        for dex, form in data.wild:
            mixin.wild[dex][form] += 1
        for spec, gender, form in data.trainer:
            mixin.trainer[spec][gender][form] += 1
    elif item.name.startswith("[Species]"):  # "[Species] 1 0, 585 2, 152 1 0"
        for spec in item.name[10:].split(","):
            parts = spec.split()
            if len(parts) == 2:
                mixin.wild[int(parts[0])][int(parts[1])] += 1
            elif len(parts) == 3:
                mixin.trainer[int(parts[0])][int(parts[1])][int(parts[2])] += 1
            else:
                raise ValueError(item.name)
    else:
        raise ValueError(item.name)


def remove_encounter(world: "PokemonBWWorld", state: CollectionState | PokemonBWMixin, item: Item):
    mixin = state.pokemon_bw_encounters[world.player]
    if item.name.startswith("[Region]"):  # "[Region] Nuvema Town"
        data = world.regions_mixin[item.name[9:]]
        mixin.lvl[data.max_lvl // 5] -= 1
        for dex, form in data.wild:
            mixin.wild[dex][form] -= 1
        for spec, gender, form in data.trainer:
            mixin.trainer[spec][gender][form] -= 1
    elif item.name.startswith("[Species]"):  # "[Species] 1 0, 585 2, 152 1 0"
        for spec in item.name[10:].split(","):
            parts = spec.split()
            if len(parts) == 2:
                mixin.wild[int(parts[0])][int(parts[1])] -= 1
            elif len(parts) == 3:
                mixin.trainer[int(parts[0])][int(parts[1])][int(parts[2])] -= 1
            else:
                raise ValueError(item.name)
    else:
        raise ValueError(item.name)
