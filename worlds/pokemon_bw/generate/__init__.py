from dataclasses import dataclass
from typing import Self, TYPE_CHECKING, Iterator, Literal, Callable, TypeVar, Iterable

from ..data import InclusionRule, ExtendedRule, SpeciesData, LevelUpMovesetData, TMHMMovesetData, MoveData, \
    EntranceKey, ExtRulesTuple
from ..data.pokemon import movesets_level_up, movesets_tm_hm
from ..data.locations.encounters.methods import methods_table

if TYPE_CHECKING:
    from .. import PokemonBWWorld

T = TypeVar("T")
U = TypeVar("U")

new_0: Callable = lambda: 0
copy_0: Callable = lambda _: 0


class CounterList(list[int]):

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

    def copy(self) -> Self:
        return CounterList(val for val in self)


class ExpansionList(list[U]):

    def __init__(self, seq: Iterable | int = (), new_element: Callable[[], U] = new_0, expand_on_get: bool = False,
                 element_copy: Callable[[U], U] = copy_0):
        self.new_element = new_element
        self.expand_on_get = expand_on_get
        self.element_copy = element_copy
        if isinstance(seq, int):
            seq = (new_element(), ) * seq
        super().__init__(seq)

    def __setitem__(self, key: int, value: U):
        if len(self) < key + 1:
            self.extend(self.new_element() for _ in range(key + 1 - len(self)))
        super().__setitem__(key, value)

    def __getitem__(self, key: int) -> U:
        if len(self) < key + 1:
            if self.expand_on_get:
                self[key] = ret = self.new_element()
                return ret
            return self.new_element()
        return super().__getitem__(key)

    def copy(self) -> Self:
        return ExpansionList((self.element_copy(val) for val in self), self.new_element, self.expand_on_get,
                            self.element_copy)


class EvoLine:
    type: str
    members: set[int] | Self  # ONLY LOOKUP

    def search(self) -> Self:
        curr = self
        while isinstance(curr.members, EvoLine):
            curr = curr.members
        return curr

    def __contains__(self, item: int):
        return item in self.search().members

    def merge(self, other: Self):
        this, other = self.search(), other.search()
        new_line = EvoLine()
        new_line.type, new_line.members = this.type, this.members | other.members
        this.members, other.members = new_line, new_line


class SpeciesEntry:
    dex_name: str
    species_name: str
    dex_number: int
    form: int

    types: tuple[str, str]
    base_stats: tuple[int, int, int, int, int, int]
    base_stats_copy: tuple[int, int, int, int, int, int]
    catch_rate: int
    gender_ratio: int
    gender_ratio_copy: int
    exp_curve: int
    abilities: tuple[str, str, str]
    """(primary, secondary, hidden)"""

    evolution_stage: int
    """starts with 1 for base evolutions"""
    evolutions: list["EvolutionsEntry"] | None
    """Gets filled from outside of __init__, copied to other forms"""
    evolutions_copy: list[tuple[str, int, str]] | None
    """This is just for comparison, copied to other forms"""
    pre_evolutions: dict[Self, bool] | None
    """Only contains base forms, gets filled from outside of __init__, copied to other forms"""
    evo_line: EvoLine | None = None
    """Only instantiated when randomized, copied to other forms"""
    all_forms: list[Self | None] | None
    """Gets filled from outside of __init__, copied to other forms"""

    level_up_moves: LevelUpMovesetData | None
    """tuple(level, move name)"""
    vanilla_moves_count: int
    vanilla_move_levels: list[int]
    """Sorted in descending order"""
    tm_hm_moves: TMHMMovesetData | None
    """TM number (internal order is TM[1-95],HM[1-6])"""

    egg_groups: tuple[str, str] | None
    egg_species: str | None

    is_custom_form: bool
    custom_form_file: int
    virtual: bool
    write: int = 0
    """b0 = evolutions
    b1 = do not rando evo (i.e. plando with evo override)
    b2 = base stats
    b3 = catch rate
    b4 = levelup moveset
    b5 = types
    b6 = tm/hm compatibility
    b7 = exp curve
    b8 = egg groups
    b9 = egg species
    b10 = gender ratio"""

    def __init__(self: Self, name: str, data: SpeciesData | Self, is_copy: int = 0):
        if is_copy and data.form:
            data = data.all_forms[0]

        self.dex_name = data.dex_name or name
        self.species_name = (data.species_name or data.dex_name or name) \
            if not is_copy else (data.species_name + f" (internal form #{is_copy})")
        self.dex_number = data.dex_number
        self.form = is_copy or data.form
        self.types = data.types
        self.base_stats = data.base_stats
        self.base_stats_copy = data.base_stats if not is_copy else data.base_stats_copy
        self.catch_rate = data.catch_rate
        self.gender_ratio = data.gender_ratio
        self.gender_ratio_copy = data.gender_ratio
        self.exp_curve = data.exp_curve
        self.abilities = data.abilities
        self.evolution_stage = data.evolution_stage
        self.evolutions = None if not is_copy else data.evolutions
        self.evolutions_copy = data.evolutions if not is_copy else data.evolutions_copy
        self.pre_evolutions = (None if data.form else {}) if not is_copy else data.pre_evolutions
        self.all_forms = None if not is_copy else data.all_forms
        self.level_up_moves = data.level_up_moves if is_copy else movesets_level_up.table[name]
        self.tm_hm_moves = data.tm_hm_moves if is_copy else movesets_tm_hm.table[name]
        self.vanilla_moves_count = len(self.level_up_moves.level_up_moves) if not is_copy else data.vanilla_moves_count
        self.vanilla_move_levels = sorted(set(m[0] for m in self.level_up_moves.level_up_moves), reverse=True) \
            if not is_copy else data.vanilla_move_levels
        self.egg_groups = None if not is_copy else data.egg_groups
        self.egg_species = None if not is_copy else data.egg_species
        self.is_custom_form = data.is_custom_form
        self.custom_form_file = data.custom_form_file
        self.virtual = bool(is_copy)

        if is_copy:
            if len(self.all_forms) <= is_copy:
                self.all_forms += (None, ) * (is_copy - len(self.all_forms))
            if self.all_forms[is_copy]:
                raise Exception(f"Trying to add already existing form {is_copy} to {self.dex_name}")
            self.all_forms[is_copy] = self

    def by_form(self, form: int) -> Self:
        if len(self.all_forms) <= form:
            self.all_forms += (None,) * (form + 1 - len(self.all_forms))
        if self.all_forms[form] is None:
            self.all_forms[form] = SpeciesEntry(self.species_name, self, form)
        return self.all_forms[form]

    def has_form(self, form: int) -> bool:
        return len(self.all_forms) > form and self.all_forms[form] is not None

    def __str__(self) -> str:
        return self.species_name


@dataclass
class EvolutionsEntry:
    method: str
    value: int
    species: SpeciesEntry
    """Only contains base forms"""


@dataclass
class EncounterEntry:
    species_id: tuple[int, int]
    encounter_region: tuple[str, str, str]
    file_index: tuple[int, int, int]
    write: int
    """b0 level changed
    b1 species changed"""
    different_vanilla: bool
    min_level: int
    max_level: int
    min_max_fraction: float
    region: str = ""

    def build_region(self) -> Self:
        self.region = methods_table[self.encounter_region].region
        return self


@dataclass
class StaticEncounterEntry:
    species_id: tuple[int, int]
    encounter_region: str
    inclusion_rule: InclusionRule | None
    access_rule: ExtendedRule | None
    different_vanilla: bool
    write: int
    """b0 is species
    b1 is level"""
    level: int = 0


@dataclass
class TradeEncounterEntry:
    species_id: tuple[int, int]
    wanted_dex_number: int
    encounter_region: str
    different_vanilla: bool


@dataclass
class TrainerPokemonEntry:
    trainer_id: int
    team_number: int
    species: str
    level: int
    gender: int
    write: int
    """b0 is level
    b1 is species"""
    # ability: int
    # nature: int
    # held_item: str | None
    # moves: tuple[str, str, str, str] | None


class MoveEntry:
    id: int
    type: str
    category: Literal["Physical", "Special", "Status"]
    power: int
    accuracy: int
    pp: int
    name: str
    locked: bool
    progression: bool
    write: int = 0
    """b0 = general data
    b1 = name"""

    def __init__(self, name: str, data: MoveData):
        self.id = data.id
        self.type = data.type
        self.category = data.category
        self.power = data.power
        self.accuracy = data.accuracy
        self.pp = data.pp
        self.name = name
        self.locked = data.locked
        self.progression = data.progression


@dataclass
class EntranceEntry:
    name: str
    region: str
    warp: int | tuple[int, ...]
    type: tuple[EntranceKey, ...] | EntranceKey
    rule: ExtendedRule | ExtRulesTuple | None
    fixed: bool


@dataclass
class ConnectionEntry:
    entry_1: EntranceEntry
    entry_2: EntranceEntry


class SpeciesChecklist:
    to_check: list[SpeciesEntry]
    already_checked: set[SpeciesEntry]
    world: "PokemonBWWorld"

    def __init__(self, initial: list[SpeciesEntry], world: "PokemonBWWorld"):
        self.to_check = list({entry: 0 for entry in initial})  # list->dict->list to get rid of duplicates, no sets because determinism
        self.already_checked = set()
        self.world = world

    def __iter__(self) -> Iterator[SpeciesEntry]:
        return self.to_check.__iter__()

    def __len__(self) -> int:
        return len(self.to_check)

    def copy_list(self) -> list[SpeciesEntry]:
        return self.to_check.copy()

    def add(self, species: SpeciesEntry):
        if species in self.to_check:
            return
        if species in self.already_checked:
            return
        self.to_check.append(species)

    def check(self, species: SpeciesEntry):
        _to_check = [(species, 0)]
        opt = self.world.options
        consider_evos = opt.modify_logic.is_consider_evos and not opt.randomize_evolutions.is_every_level
        while _to_check:
            species, loop = _to_check.pop()
            if species in self.to_check:
                self.to_check.remove(species)
            if species not in self.already_checked:
                self.already_checked.add(species)
                # Looping evolutions are possible if enabled in randomization
                # Every level + Increasing stats could lead to being expected to level up some species past lvl 100
                if consider_evos and loop < 10:
                    for evolution in species.evolutions:
                        if evolution.method == "Level up with party member":
                            self.add(self.world.species_entries_by_id[(evolution.value, 0)])
                        _to_check.append((evolution.species.by_form(species.form), loop + 1))


@dataclass
class CopyGroup:
    outer: Self | None
    head: EncounterEntry
    species: SpeciesEntry | None
    chances: dict[tuple[str, str, str], int]

    def search(self) -> Self:
        current = self
        while current.outer:
            current = current.outer
        return current


class CopyChecklist:
    by_file: list[tuple[list[CopyGroup | None], ...] | None]

    def __init__(self):
        self.by_file = [None for _ in range(112)]

    def merge(self, e1: EncounterEntry, e2: EncounterEntry, chance1: int, chance2: int):
        self._check_file_list(e1)
        self._check_file_list(e2)
        e1_group, e2_group = self[e1.file_index], self[e2.file_index]
        if not e1_group and not e2_group:
            if e1.encounter_region == e2.encounter_region:
                chances = {e1.encounter_region: chance1 + chance2}
            else:
                chances = {e1.encounter_region: chance1, e2.encounter_region: chance2}
            self[e1.file_index], self[e2.file_index] = (CopyGroup(None, e1, None, chances), ) * 2
        elif e1_group and e2_group:
            e1_group, e2_group = e1_group.search(), e2_group.search()
            for reg, ch in e2_group.chances.items():
                e1_group.chances[reg] = e1_group.chances.get(reg, 0) + ch
            e2_group.outer = e1_group
            del e2_group.chances
        else:
            self._add_to(e2, e1_group, chance2) if e1_group else self._add_to(e1, e2_group, chance1)

    def _add_to(self, new: EncounterEntry, group: CopyGroup, chance: int):
        group = group.search()
        self[new.file_index] = group
        group.chances[new.encounter_region] = group.chances.get(new.encounter_region, 0) + chance

    def _check_file_list(self, entry: EncounterEntry):
        file = entry.file_index[0]
        if self.by_file[file] is None:
            if not entry.encounter_region[1]:
                self.by_file[file] = ([None] * 56, )
            else:
                self.by_file[file] = ([None] * 56, [None] * 56, [None] * 56, [None] * 56)

    def __getitem__(self, item: tuple[int, int, int]) -> CopyGroup | None:
        if self.by_file[item[0]] is None:
            return None
        return self.by_file[item[0]][item[1]][item[2]]

    def __setitem__(self, key: tuple[int, int, int], value: CopyGroup):
        """Only use from inside!"""
        self.by_file[key[0]][key[1]][key[2]] = value


def reseed(func: Callable[["PokemonBWWorld", ...], T]) -> Callable[["PokemonBWWorld", ...], T]:
    def wrapper(world: "PokemonBWWorld", *args, **kwargs) -> T:
        seed = world.random.getrandbits(64)
        world.random.seed(seed)
        ret = func(world, *args, **kwargs)
        world.random.seed(seed)
        # previous_random = world.random
        # world.random = Random(previous_random.getrandbits(64))
        # ret = func(world, *args, **kwargs)
        # world.random = previous_random
        return ret
    return wrapper
