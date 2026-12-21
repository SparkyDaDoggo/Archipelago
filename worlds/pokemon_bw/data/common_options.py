import random
from typing import Iterable, Dict, Any

from BaseClasses import PlandoOptions
from Options import OptionSet, OptionError, OptionCounter, FreezeValidKeys
from worlds.AutoWorld import World


def resolve_nested_random(value: Any, comma_strings=1, numerical_strings=True, casefold=False) -> Any:
    """Expects value to not be recursive.

    comma_strings: 0 = raw string, 1 = random list, 2 = literal list"""

    while True:
        if isinstance(value, tuple | list):
            value = random.choice(value)
        elif isinstance(value, dict):
            weights = tuple(int(v) if isinstance(v, str) and v.isnumeric() else v for v in value.values())
            if not all(isinstance(v, int) for v in weights):
                raise OptionError(f"Weighted list contains non-numeric weights: {value}")
            value = random.choices(tuple(value), weights)[0]
        elif comma_strings and isinstance(value, str) and "," in value:
            value = tuple(v.strip() for v in value.split(","))
            if comma_strings == 2:
                return value
            value = random.choice(value)
        elif numerical_strings and isinstance(value, str) and value.isnumeric():
            return int(value)
        else:
            return value if not casefold or not isinstance(value, str) else value.casefold()


class AssembleToggles(FreezeValidKeys):

    def __new__(mcs, name: str, bases: tuple[type, ...], attrs: dict[str, Any]):
        toggles: list[tuple[str, tuple[bool, str] | bool]] = [(key[3:], value) for key, value in attrs.items()
                                                              if key.startswith("is_")]
        hidden_toggles: list[tuple[str, tuple[bool, str] | bool]] = [(key[4:], value) for key, value in attrs.items()
                                                                     if key.startswith("_is_")]
        for i in range(len(toggles)):
            if not isinstance(toggles[i][1], tuple):
                toggles[i] = toggles[i][0], (toggles[i][1], toggles[i][0].replace("_", " ").capitalize())
        for i in range(len(hidden_toggles)):
            if not isinstance(hidden_toggles[i][1], tuple):
                hidden_toggles[i] = hidden_toggles[i][0], (hidden_toggles[i][1],
                                                           hidden_toggles[i][0].replace("_", " ").capitalize())
        toggles: list[tuple[str, tuple[bool, str]]]
        hidden_toggles: list[tuple[str, tuple[bool, str]]]
        attrs["_toggles"] = toggles
        attrs["_h_toggles"] = hidden_toggles
        attrs["valid_keys"] = attrs["valid_keys"] if "valid_keys" in attrs else []
        attrs["default"] = attrs["default"] if "default" in attrs and isinstance(attrs["default"], list) else []
        for key, data in toggles:
            if data[1] not in attrs["valid_keys"]:
                attrs["valid_keys"].append(data[1])
            if data[0] and data[1] not in attrs["default"]:
                attrs["default"].append(data[1])
        for key, data in hidden_toggles:
            if data[0] and data[1] not in attrs["default"]:
                attrs["default"].append(data[1])
        cls = super().__new__(mcs, name, bases, attrs)
        return cls


class ToggleSet(OptionSet, metaclass=AssembleToggles):
    valid_keys_casefold = True
    auto_add_if_any: str | None = None
    _toggles: list[tuple[str, tuple[bool, str]]]
    _h_toggles: list[tuple[str, tuple[bool, str]]]
    aliases_convert: list[tuple[str, str]] = []
    ignore_deprecated: list[str] = []

    def __init__(self, value: Iterable[str], random_str: str | None = None):
        super().__init__(value, random_str)
        self.value: set[str] = set(val.casefold() for val in value)
        for alias, actual in self.aliases_convert:
            if alias.casefold() in self.value:
                self.value.add(actual.casefold())
                self.value.remove(alias.casefold())
        for to_ignore in self.ignore_deprecated:
            if to_ignore.casefold() in self.value:
                self.value.remove(to_ignore.casefold())
        if self.auto_add_if_any is not None and len(self.value) and self.auto_add_if_any.casefold() not in self:
            self.value.add(self.auto_add_if_any.casefold())
        for key, data in self._toggles:
            setattr(self, "is_"+key, data[1].casefold() in self.value)
        for key, data in self._h_toggles:
            setattr(self, "_is_"+key, data[1].casefold() in self.value)

    def __contains__(self, item: str):
        return item.casefold() in self.value

    @classmethod
    def from_any(cls, data: Any):
        if isinstance(data, str):
            return cls.from_text(str(data))
        if isinstance(data, list | tuple | set):
            data = list(ddd for d in data
                        if (dd := resolve_nested_random(d, comma_strings=2)) is not None
                        for ddd in (dd if isinstance(dd, tuple) else (dd,)))
            return cls(data)
        raise OptionError(f"Cannot Convert from non-list, got {type(data)}")

    def verify_keys(self) -> None:
        if self.valid_keys:
            dataset = set(word.casefold() for word in self.value)
            extra = (dataset -
                     set(key.casefold() for key in self._valid_keys) -
                     set(data[1].casefold() for key, data in self._h_toggles))
            if extra:
                raise OptionError(
                    f"Found unexpected key {', '.join(extra)} in {getattr(self, 'display_name', self)}. "
                    f"Allowed keys: {self._valid_keys}."
                )


class ExtendedOptionCounter(OptionCounter):
    value: dict[str, int]
    individual_min_max: dict[str, tuple[int, int]] = {}
    min_max_pairs: list[tuple[str, str]] = []
    fill_defaults: bool = False

    @classmethod
    def from_any(cls, data: Dict[str, Any]):
        if not isinstance(data, dict):
            raise OptionError(f"Cannot Convert from non-dictionary, got {type(data)}")
        data = data.copy()
        if cls.fill_defaults:
            for key in cls.valid_keys:
                if key not in data:
                    if key in cls.default:
                        data[key] = cls.default[key]
                    else:
                        data[key] = 0
                data[key] = cls.resolve_value(data[key], key)
        return cls(data)

    def verify(self, world: type[World], player_name: str, plando_options: PlandoOptions) -> None:
        super().verify(world, player_name, plando_options)

        errors = []

        for key in self.value:
            if key in self.individual_min_max:
                _min, _max = self.individual_min_max[key]
                if not _min <= self.value[key] <= _max:
                    errors.append(f"{key}: {self.value[key]} not in range {_min} to {_max}")

        for min_key, max_key in self.min_max_pairs:
            if min_key in self.value and max_key in self.value:
                if self.value[min_key] > self.value[max_key]:
                    errors.append(f"{min_key} is higher than {max_key}")

        if len(errors) != 0:
            errors = [f"For option {getattr(self, 'display_name', self)} of player {player_name}:"] + errors
            raise OptionError("\n".join(errors))

    @classmethod
    def resolve_value(cls, val: int | dict[Any, int] | list | str, key: str) -> int:
        if isinstance(val, int):
            return val
        elif isinstance(val, list):
            return cls.resolve_value(random.choice(val), key)
        elif isinstance(val, dict):
            return cls.resolve_value(random.choices(list(val.keys()), list(val.values())), key)
        elif isinstance(val, str) and val.startswith("random"):
            if val == "random":
                return random.randint(*(cls.individual_min_max[key]))
            elif val.startswith("random-range-"):
                parts = val.split("-")
                if parts[-2].isnumeric() and parts[-1].isnumeric():
                    start = int(parts[-2])
                    end = int(parts[-1])
                    _min, _max = cls.individual_min_max[key]
                    if _min <= start <= _max and _min <= end <= _max and start <= end:
                        return random.randint(start, end)
        raise OptionError(
            f"Invalid value \"{val}\" for key \"{key}\" in option \"{getattr(cls, 'display_name', cls)}\"."
        )
