from typing import TYPE_CHECKING

from ....locations import PokemonBWLocation
from ....data import AccessRule

if TYPE_CHECKING:
    from .... import PokemonBWWorld
    from BaseClasses import Region
    from ... import SpeciesEntry


def lookup(domain: int) -> dict[str, int]:
    from ....data.locations.sanity.countsanity import gendercountsanity

    to_shift = {"male": 0, "female": 1, "any": 2}
    return {name: number * 3 + to_shift[gender] + domain for name, (number, gender) in gendercountsanity.items()}


def create(world: "PokemonBWWorld", catchable_species_data: dict[str, "SpeciesEntry"],
           seeable_species_data: dict[tuple[str, int], "SpeciesEntry"]) -> None:
    from ....data.locations.rules import build_gender_seen_rule

    if not world.options.gendercountsanity["Maximum"]:
        return

    def get_rule(x: int, gender: int) -> AccessRule:
        x = min(x, 1298) if gender == 2 else min(x, 649)
        if (build_gender_seen_rule, gender, x) not in world.rules_dict:
            world.rules_dict[build_gender_seen_rule, gender, x] = build_gender_seen_rule(x, gender, world)
        return world.rules_dict[build_gender_seen_rule, gender, x]

    r: "Region" = world.regions["Pokédex"]
    option = world.options.gendercountsanity
    genderable_dex = set()  # Only for counting
    is_any_gender = world.options.gendercountmode == "any"
    for data in seeable_species_data.values():
        if data.gender_ratio in world.options.gendersanity.gender_threshold:
            genderable_dex.add(data.dex_number)
    for data in catchable_species_data.values():
        if data.gender_ratio in world.options.gendersanity.gender_threshold:
            genderable_dex.add(data.dex_number)
    maximum = min(len(genderable_dex) * 2, option["Maximum"])

    def create_location(count: int, gender_name: str, gender: int) -> None:
        loc_name = f"Pokédex - See {count} {gender_name} Pokémon"
        l: PokemonBWLocation = PokemonBWLocation(world.player, loc_name, world.location_name_to_id[loc_name], r)
        rule_count = count if not is_any_gender else (count // 2 + count % 2)
        l.access_rule = get_rule(min(rule_count + option["Leniency"], maximum), gender)
        r.locations.append(l)

    if is_any_gender:
        for c in range(1, maximum+1):
            if c % option["Steps"]:
                continue
            create_location(c, "gendered", 2)
        if maximum == option["Maximum"] and maximum % option["Steps"]:
            create_location(maximum, "gendered", 2)
    else:
        max_per_gender = min(maximum, len(genderable_dex))
        male_loc_count = world.random.randint(maximum - max_per_gender, max_per_gender)
        female_loc_count = maximum - male_loc_count
        assert male_loc_count + female_loc_count == maximum
        for c in range(1, male_loc_count+1):
            if c % option["Steps"]:
                continue
            create_location(c, "male", 0)
        for c in range(1, female_loc_count+1):
            if c % option["Steps"]:
                continue
            create_location(c, "female", 1)
        if male_loc_count % option["Steps"]:
            create_location(male_loc_count, "male", 0)
        if female_loc_count % option["Steps"]:
            create_location(female_loc_count, "female", 1)

    world.disallowed_all_seen.extend(dex for dex in range(1, 650) if dex not in world.disallowed_all_seen)
