from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..bizhawk_client import PokemonBWClient
    from worlds._bizhawk.context import BizHawkClientContext


async def receive_dl(client: "PokemonBWClient", ctx: "BizHawkClientContext"):

    if client.received_deathlink:
        if not await client.read_var(ctx, 0x76):
            client.received_deathlink = False
            await client.write_set_flag(ctx, 0x1F3)
            await client.write_var(ctx, 0x76, 9605)


async def check_send_dl(client: "PokemonBWClient", ctx: "BizHawkClientContext"):

    if "DeathLink" in ctx.tags and client.get_flag(0x1EF):
        if client.get_flag(0x1F3):
            await client.write_unset_flag(ctx, 0x1F3)
        else:
            from ..data.text.deathlink import messages
            import random
            msg = messages
            while not isinstance(msg, str):
                msg = random.choice(msg)
            await ctx.send_death(ctx.player_names[ctx.slot] + msg)
        await client.write_unset_flag(ctx, 0x1EF)
