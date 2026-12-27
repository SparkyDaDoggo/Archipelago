from .classification import *
from .. import FlyItemData

special: dict[str, FlyItemData] = {
    "Fly Unlock (Black City)": FlyItemData(0x28C, 2492, always_progression),
    "Fly Unlock (White Forest)": FlyItemData(0x28D, 2492, always_progression),
    "Fly Unlock (Black City/White Forest)": FlyItemData(0x28E, 2492, always_progression),
    "Fly Unlock (Victory Road)": FlyItemData(0x28F, 2495, always_progression),
    "Fly Unlock (Pokémon League)": FlyItemData(0x290, 2491, always_progression),
    # Flag 2494 is Unity Tower, which isn't used in AP
}

table: dict[str, FlyItemData] = {
    "Fly Unlock (Nuvema Town)": FlyItemData(0x280, 2480, always_progression),
    "Fly Unlock (Accumula Town)": FlyItemData(0x281, 2481, always_progression),
    "Fly Unlock (Striaton City)": FlyItemData(0x282, 2482, always_progression),
    "Fly Unlock (Nacrene City)": FlyItemData(0x283, 2483, always_progression),
    "Fly Unlock (Castelia City)": FlyItemData(0x284, 2484, always_progression),
    "Fly Unlock (Nimbasa City)": FlyItemData(0x285, 2485, always_progression),
    "Fly Unlock (Driftveil City)": FlyItemData(0x286, 2486, always_progression),
    "Fly Unlock (Mistralton City)": FlyItemData(0x287, 2487, always_progression),
    "Fly Unlock (Icirrus City)": FlyItemData(0x288, 2488, always_progression),
    "Fly Unlock (Opelucid City)": FlyItemData(0x289, 2489, always_progression),
    "Fly Unlock (Lacunosa Town)": FlyItemData(0x28A, 2490, always_progression),
    "Fly Unlock (Undella Town)": FlyItemData(0x28B, 2493, always_progression),
}
