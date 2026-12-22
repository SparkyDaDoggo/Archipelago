from typing import TYPE_CHECKING
import worlds._bizhawk as bizhawk

if TYPE_CHECKING:
    from ..bizhawk_client import PokemonBWClient
    from worlds._bizhawk.context import BizHawkClientContext


async def check_flag_locations(client: "PokemonBWClient", ctx: "BizHawkClientContext") -> list[int]:

    if not any(client.missing_flag_loc_ids):
        return []

    locations_to_check: list[int] = []
    read = await bizhawk.read(
        ctx.bizhawk_ctx, (
            (client.save_data_address + client.flags_offset, client.flag_bytes_amount, client.ram_read_write_domain),
        )
    )
    flags_buffer = read[0]
    for eight_flags in range(client.flag_bytes_amount):
        if client.flags_cache[eight_flags] != flags_buffer[eight_flags]:
            merge = client.flags_cache[eight_flags] | flags_buffer[eight_flags]
            if client.flags_cache[eight_flags] != merge:
                for bit in range(8):
                    if merge & (1 << bit) != 0:
                        missing_ids = client.missing_flag_loc_ids[eight_flags*8+bit]
                        for loc_id in missing_ids:
                            locations_to_check.append(loc_id)
                        missing_ids.clear()
            client.flags_cache[eight_flags] = merge
    return locations_to_check


async def check_dex_locations(client: "PokemonBWClient", ctx: "BizHawkClientContext") -> list[int]:

    if not (any(client.missing_dex_flag_loc_ids) or any(client.missing_dexcount_loc_ids)):
        return []

    read = await bizhawk.read(
        ctx.bizhawk_ctx, (
            (client.save_data_address + client.dex_offset, client.dex_bytes_amount, client.ram_read_write_domain),
        )
    )
    dex_buffer = read[0]

    if dex_buffer == client.dex_cache:
        return []

    locations_to_check: list[int] = []
    dex_nums = set()
    for eight_flags in range(client.dex_bytes_amount):
        client.dex_cache[eight_flags] = dex_buffer[eight_flags]
        for bit in range(8):
            if (dex_num := eight_flags * 8 + bit + 1) >= client.dex_amount:
                break
            if dex_buffer[eight_flags] & (1 << bit):
                dex_nums.add(dex_num)

    for dex_num in dex_nums:
        locations_to_check += client.missing_dex_flag_loc_ids[dex_num]
        client.missing_dex_flag_loc_ids[dex_num].clear()
    for count in range(1, len(dex_nums) + 1):
        locations_to_check += client.missing_dexcount_loc_ids[count]
        client.missing_dexcount_loc_ids[count].clear()

    return locations_to_check


async def check_seen_locations(client: "PokemonBWClient", ctx: "BizHawkClientContext") -> list[int]:

    if not (any(client.missing_seen_loc_ids) or any(client.missing_seencount_loc_ids) or
            any(client.missing_gender_loc_ids[0]) or any(client.missing_gender_loc_ids[1]) or
            any(client.missing_gendercount_loc_ids["male"]) or any(client.missing_gendercount_loc_ids["female"]) or
            any(client.missing_gendercount_loc_ids["any"]) or
            any(client.missing_shiny_loc_ids) or any(client.missing_shinycount_loc_ids) or
            any(client.missing_shinygender_loc_ids[0]) or any(client.missing_shinygender_loc_ids[1]) or
            any(client.missing_shinygendercount_loc_ids["male"]) or any(client.missing_shinygendercount_loc_ids["female"]) or
            any(client.missing_shinygendercount_loc_ids["any"])):
        return []

    read = await bizhawk.read(
        ctx.bizhawk_ctx, (
            (client.save_data_address + client.dex_seen_offsets[0], client.dex_bytes_amount, client.ram_read_write_domain),
            (client.save_data_address + client.dex_seen_offsets[1], client.dex_bytes_amount, client.ram_read_write_domain),
            (client.save_data_address + client.dex_seen_offsets[2], client.dex_bytes_amount, client.ram_read_write_domain),
            (client.save_data_address + client.dex_seen_offsets[3], client.dex_bytes_amount, client.ram_read_write_domain),
        )
    )
    seen_male_buffer, seen_female_buffer, shiny_male_buffer, shiny_female_buffer = seen_buffers = read[0], read[1], read[2], read[3]
    cache0, cache1, cache2, cache3 = client.dex_seen_caches
    # Seen flags should never be unchecked

    if all(seen_buffers[i] == client.dex_seen_caches[i] for i in range(4)):
        return []

    locations_to_check: list[int] = []
    seen_dex_nums = set()
    shiny_dex_nums = set()
    male_dex_nums = set()
    female_dex_nums = set()
    shiny_male_dex_nums = set()
    shiny_female_dex_nums = set()
    for eight_flags in range(client.dex_bytes_amount):
        cache0[eight_flags] = seen_male_buffer[eight_flags]
        cache1[eight_flags] = seen_female_buffer[eight_flags]
        cache2[eight_flags] = shiny_male_buffer[eight_flags]
        cache3[eight_flags] = shiny_female_buffer[eight_flags]
        for bit in range(8):
            if (dex_num := eight_flags * 8 + bit + 1) >= client.dex_amount:
                break
            # seen male
            if cache0[eight_flags] & (1 << bit):
                seen_dex_nums.add(dex_num)
                male_dex_nums.add(dex_num)
            # seen female
            if cache1[eight_flags] & (1 << bit):
                seen_dex_nums.add(dex_num)
                female_dex_nums.add(dex_num)
            # shiny male
            if cache2[eight_flags] & (1 << bit):
                seen_dex_nums.add(dex_num)
                shiny_dex_nums.add(dex_num)
                shiny_male_dex_nums.add(dex_num)
            # shiny female
            if cache3[eight_flags] & (1 << bit):
                seen_dex_nums.add(dex_num)
                shiny_dex_nums.add(dex_num)
                shiny_female_dex_nums.add(dex_num)

    for dex_num in seen_dex_nums:
        locations_to_check += client.missing_seen_loc_ids[dex_num]
        client.missing_seen_loc_ids[dex_num].clear()
    for count in range(1, len(seen_dex_nums) + 1):
        locations_to_check += client.missing_seencount_loc_ids[count]
        client.missing_seencount_loc_ids[count].clear()

    for dex_num in male_dex_nums:
        if loc_id := client.missing_gender_loc_ids[0][dex_num]:
            locations_to_check.append(loc_id)
            client.missing_gender_loc_ids[0][dex_num] = 0
    for dex_num in female_dex_nums:
        if loc_id := client.missing_gender_loc_ids[1][dex_num]:
            locations_to_check.append(loc_id)
            client.missing_gender_loc_ids[1][dex_num] = 0
    for count in range(1, len(male_dex_nums) + 1):
        if loc_id := client.missing_gendercount_loc_ids["male"][count]:
            locations_to_check.append(loc_id)
            client.missing_gendercount_loc_ids["male"][count] = 0
    for count in range(1, len(female_dex_nums) + 1):
        if loc_id := client.missing_gendercount_loc_ids["female"][count]:
            locations_to_check.append(loc_id)
            client.missing_gendercount_loc_ids["female"][count] = 0
    for count in range(1, len(male_dex_nums) + len(female_dex_nums) + 1):
        if loc_id := client.missing_gendercount_loc_ids["any"][count]:
            locations_to_check.append(loc_id)
            client.missing_gendercount_loc_ids["any"][count] = 0

    for dex_num in shiny_dex_nums:
        locations_to_check += client.missing_shiny_loc_ids[dex_num]
        client.missing_shiny_loc_ids[dex_num].clear()
    for count in range(1, len(shiny_dex_nums) + 1):
        locations_to_check += client.missing_shinycount_loc_ids[count]
        client.missing_shinycount_loc_ids[count].clear()

    for dex_num in shiny_male_dex_nums:
        if loc_id := client.missing_shinygender_loc_ids[0][dex_num]:
            locations_to_check.append(loc_id)
            client.missing_shinygender_loc_ids[0][dex_num] = 0
    for dex_num in shiny_female_dex_nums:
        if loc_id := client.missing_shinygender_loc_ids[1][dex_num]:
            locations_to_check.append(loc_id)
            client.missing_shinygender_loc_ids[1][dex_num] = 0
    for count in range(len(shiny_male_dex_nums)):
        if loc_id := client.missing_shinygendercount_loc_ids["male"][count]:
            locations_to_check.append(loc_id)
            client.missing_shinygendercount_loc_ids["male"][count] = 0
    for count in range(len(shiny_female_dex_nums)):
        if loc_id := client.missing_shinygendercount_loc_ids["female"][count]:
            locations_to_check.append(loc_id)
            client.missing_shinygendercount_loc_ids["female"][count] = 0
    for count in range(len(shiny_male_dex_nums) + len(shiny_female_dex_nums)):
        if loc_id := client.missing_shinygendercount_loc_ids["any"][count]:
            locations_to_check.append(loc_id)
            client.missing_shinygendercount_loc_ids["any"][count] = 0

    return locations_to_check


async def check_form_locations(client: "PokemonBWClient", ctx: "BizHawkClientContext") -> list[int]:

    if not (any(client.missing_form_loc_ids) or any(client.missing_formcount_loc_ids) or
            any(client.missing_shinyform_loc_ids) or any(client.missing_shinycount_loc_ids)):
        return []

    read = await bizhawk.read(
        ctx.bizhawk_ctx, (
            (client.save_data_address + client.dex_forms_offsets[0], client.dex_forms_bytes_amount, client.ram_read_write_domain),
            (client.save_data_address + client.dex_forms_offsets[1], client.dex_forms_bytes_amount, client.ram_read_write_domain),
        )
    )
    forms_buffer, shiny_forms_buffer = forms_buffers = read[0], read[1]
    cache4, cache5 = client.dex_form_caches
    # Seen flags should never be unchecked

    if all(forms_buffers[i] == client.dex_form_caches[i] for i in range(2)):
        return []

    locations_to_check: list[int] = []
    forms_dex_nums = set()
    shiny_forms_dex_nums = set()
    for eight_flags in range(client.dex_forms_bytes_amount):
        cache4[eight_flags] = forms_buffer[eight_flags]
        cache5[eight_flags] = shiny_forms_buffer[eight_flags]
        for bit in range(8):
            # Breaking this loop if form_flag >= client.dex_forms_amount is not need,
            #  since bytes count is dividable by forms amount
            # forms
            if cache4[eight_flags] & (1 << bit):
                forms_dex_nums.add(eight_flags * 8 + bit)
            # shiny forms
            if cache5[eight_flags] & (1 << bit):
                forms_dex_nums.add(eight_flags * 8 + bit)
                shiny_forms_dex_nums.add(eight_flags * 8 + bit)

    for form_flag in forms_dex_nums:
        locations_to_check += client.missing_form_loc_ids[form_flag]
        client.missing_form_loc_ids[form_flag].clear()
    for count in range(1, len(forms_dex_nums) + 1):
        locations_to_check += client.missing_formcount_loc_ids[count]
        client.missing_formcount_loc_ids[count].clear()

    for form_flag in shiny_forms_dex_nums:
        locations_to_check += client.missing_form_loc_ids[form_flag]
        client.missing_form_loc_ids[form_flag].clear()
        locations_to_check += client.missing_shinyform_loc_ids[form_flag]
        client.missing_shinyform_loc_ids[form_flag].clear()
    for count in range(1, len(shiny_forms_dex_nums) + 1):
        locations_to_check += client.missing_formcount_loc_ids[count]
        client.missing_formcount_loc_ids[count].clear()
        locations_to_check += client.missing_shinyformcount_loc_ids[count]
        client.missing_shinyformcount_loc_ids[count].clear()

    return locations_to_check
