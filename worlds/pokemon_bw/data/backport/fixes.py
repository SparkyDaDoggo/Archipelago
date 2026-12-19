from . import WarpFix, PermissionFix, NewNPC

warp_fixes: list[WarpFix] = [
    WarpFix((427, 0), (437, 0)),  # Aspertia - Route 19
    WarpFix((448, 0), (446, 0)),  # Virbank - Route 20
    WarpFix((448, 2), (566, 0)),  # Virbank - Pokestar
    # WarpFix((00000, 00000), (00000, 00000)),
    # WarpFix((00000, 00000), (00000, 00000)),
    # WarpFix((00000, 00000), (00000, 00000)),
    # WarpFix((00000, 00000), (00000, 00000)),
    # WarpFix((00000, 00000), (00000, 00000)),
]

perms_fixes: list[PermissionFix] = [
    PermissionFix(0, ("inclinations", "distances"), (0, False, 8, 24), (9, 12), ((9, 11), (9, 10), )),  # Route 20 stairs
    PermissionFix(0, ("inclinations", "distances"), (0, False, 8, 24), (8, 12), ((8, 11), (8, 10), )),
    PermissionFix(0, ("inclinations", "distances"), (0, False, 8, 24), (10, 12), ((10, 11), (10, 10), )),
    # PermissionFix(("inclinations", "distances"), (00000, 00000, 00000), (00000, 00000), ((00000, 00000), (00000, 00000), )),
    # PermissionFix(("inclinations", "distances"), (00000, 00000, 00000), (00000, 00000), ((00000, 00000), (00000, 00000), )),
    # PermissionFix(("inclinations", "distances"), (00000, 00000, 00000), (00000, 00000), ((00000, 00000), (00000, 00000), )),
    # PermissionFix(("inclinations", "distances"), (00000, 00000, 00000), (00000, 00000), ((00000, 00000), (00000, 00000), )),
]

new_npc: list[NewNPC] = [
    NewNPC(427, 632, 24, 11832),  # Blocking Aspertia Gym
    NewNPC(448, 3656, 0, 10696),  # Blocking Virbank Gym
    NewNPC(447, 312, 16, 344),  # Blocking Pokestar Studios Filming Building
    NewNPC(447, 328, 16, 344),
    NewNPC(447, 344, 16, 344),
    NewNPC(447, 712, 40, 312),  # Blocking Pokestar Studios Main Lounge
    NewNPC(447, 728, 40, 312),
    NewNPC(447, 744, 40, 312),
    NewNPC(452, 104, 0, 56, sprite=71, script=2, direction=1),  # Virbank sailor
    NewNPC(453, 312, 0, 552, sprite=71, script=3),  # Nature Preserve pilot
    # NewNPC(00000, 00000, 00000, 00000, sprite=00000, script=00000, direction=00000, flag=00000),
    # NewNPC(00000, 00000, 00000, 00000, sprite=00000, script=00000, direction=00000, flag=00000),
    # NewNPC(00000, 00000, 00000, 00000, sprite=00000, script=00000, direction=00000, flag=00000),
]
