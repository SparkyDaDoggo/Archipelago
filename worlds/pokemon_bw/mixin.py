import time
from typing import Self, TYPE_CHECKING, Callable

from BaseClasses import MultiWorld, CollectionState, Item
from worlds.AutoWorld import LogicMixin
from .data.version.game import name as game_name
from .data.locations.encounters.regions import region_list
from .generate import CounterList, ExpansionList

if TYPE_CHECKING:
    from . import PokemonBWWorld

new_wild_counterlist: Callable[[], CounterList] = lambda: CounterList(1)
new_trainer_counterlist: Callable[[], tuple[CounterList, CounterList, CounterList]] = lambda: (
    CounterList(1), CounterList(1), CounterList()
)
copy_wilds: Callable[[CounterList], CounterList] = lambda clist: clist.copy()
copy_trainers: Callable = lambda tclist: (tclist[0].copy(), tclist[1].copy(), tclist[2].copy())


class EncounterMixinData:

    def __init__(self):
        self.max_lvl = 1
        self.wild: list[tuple[int, int]] = []
        self.trainer: list[tuple[int, int, int]] = []
        self.trainer_ids: list[int] = []
        self.methods: list[tuple[int, int, str]] = []


class EncounterMixin:

    def __init__(self):
        self.lvl = [0] * 21
        self.wild: ExpansionList[CounterList] = ExpansionList(0, new_wild_counterlist, True, copy_wilds)
        self.trainer: ExpansionList[tuple[CounterList, CounterList, CounterList]] = ExpansionList(
            0, new_trainer_counterlist, True, copy_trainers
        )
        self.trainer_ids = 0  # bitmap, assumes every trainer ID exists only once in all mixin data
        self.methods: list[tuple[dict[str, int], ...]] = [()] * len(region_list)
        for name, data in region_list.items():
            if not data.seasons:
                self.methods[data.file] = ({m: 0 for m in data.methods}, )
            else:
                self.methods[data.file] = (
                    {m: 0 for m in data.spring_methods},
                    {m: 0 for m in data.summer_methods},
                    {m: 0 for m in data.autumn_methods},
                    {m: 0 for m in data.winter_methods},
                )

    def catch(self, dex: int) -> bool:
        return any(self.wild[dex])

    def catch_form(self, dex: int, form: int) -> int:
        return self.wild[dex][form]

    def catch_all(self, *species: tuple[int, int]) -> bool:
        return all(self.wild[dex][form] for dex, form in species)

    def catch_any(self, *species: tuple[int, int]) -> bool:
        return any(self.wild[dex][form] for dex, form in species)

    def see(self, dex: int) -> bool:
        return any(self.wild[dex]) or any(self.trainer[dex][0]) or any(self.trainer[dex][1]) or any(self.trainer[dex][2])

    def see_form(self, dex: int, form: int) -> int:
        return self.wild[dex][form] or self.trainer[dex][0][form] or self.trainer[dex][1][form] or self.trainer[dex][2][form]

    def see_gender(self, dex: int, gender: int) -> bool:
        return any(self.wild[dex]) or any(self.trainer[dex][gender])

    def see_gender_form(self, dex: int, gender: int, form: int) -> int:
        return self.wild[dex][form] or self.trainer[dex][gender][form]

    def see_all(self, *species: tuple[int, int, int]) -> bool:
        for dex, gender, form in species:
            if (
                gender == -1 and not self.wild[dex][form] and
                not self.trainer[dex][0][form] and not self.trainer[dex][1][form] and not self.trainer[dex][2][form]
            ):
                return False
            if gender != -1 and not self.wild[dex][form] and not self.trainer[dex][gender][form]:
                return False
        return True

    def see_any(self, *species: tuple[int, int, int]) -> bool:
        for dex, gender, form in species:
            if (
                gender == -1 and not self.wild[dex][form] and
                not self.trainer[dex][0][form] and not self.trainer[dex][1][form] and not self.trainer[dex][2][form]
            ):
                continue
            if gender != -1 and not self.wild[dex][form] and not self.trainer[dex][gender][form]:
                continue
            return True
        return False

    def copy(self) -> Self:
        ret = EncounterMixin()
        ret.lvl = self.lvl.copy()
        ret.wild = self.wild.copy()
        ret.trainer = self.trainer.copy()
        return ret


class PokemonBWMixin(LogicMixin):
    pokemon_bw_encounters: dict[int, EncounterMixin]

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


def collect_encounter(world: "PokemonBWWorld", state: CollectionState | PokemonBWMixin, item: Item) -> bool:
    mixin = state.pokemon_bw_encounters[world.player]
    if item.name.startswith("[Mixin]"):  # "[Mixin] Nuvema Town"
        data = world.mixin_data[item.name[8:]]
        mixin.lvl[data.max_lvl // 5] += 1
        for dex, form in data.wild:
            mixin.wild[dex][form] += 1
        for spec, gender, form in data.trainer:
            mixin.trainer[spec][gender][form] += 1
        for t_id in data.trainer_ids:
            mixin.trainer_ids += 1 << t_id
        for file, season, method in data.methods:
            mixin.methods[file][season][method] += 1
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
        return False
    return True


def remove_encounter(world: "PokemonBWWorld", state: CollectionState | PokemonBWMixin, item: Item) -> bool:
    mixin = state.pokemon_bw_encounters[world.player]
    if item.name.startswith("[Mixin]"):  # "[Mixin] Nuvema Town"
        data = world.mixin_data[item.name[8:]]
        mixin.lvl[data.max_lvl // 5] -= 1
        for dex, form in data.wild:
            mixin.wild[dex][form] -= 1
        for spec, gender, form in data.trainer:
            mixin.trainer[spec][gender][form] -= 1
        for t_id in data.trainer_ids:
            mixin.trainer_ids -= 1 << t_id
        for file, season, method in data.methods:
            mixin.methods[file][season][method] -= 1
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
        return False
    return True
