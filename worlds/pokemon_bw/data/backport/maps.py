from . import ZonePort

map_ports: list[ZonePort] = [
    ZonePort(427, encounter_id=112),  # Aspertia City
    ZonePort(428, parent_zone=427, port_matrix=True),
    ZonePort(429, parent_zone=427, port_matrix=True),
    ZonePort(430, parent_zone=427, port_matrix=True),
    ZonePort(431, parent_zone=427, port_matrix=True),
    ZonePort(432, parent_zone=427, port_matrix=True),
    ZonePort(433, parent_zone=427, port_matrix=True),
    ZonePort(434, parent_zone=427, port_matrix=True),
    ZonePort(435, parent_zone=427, port_matrix=True),
    ZonePort(437, encounter_id=113),  # Route 19
    ZonePort(439),  # Floccesy Town
    ZonePort(440, port_matrix=True, parent_zone=439),
    ZonePort(441, port_matrix=True, parent_zone=439),
    ZonePort(442, port_matrix=True, parent_zone=439),
    ZonePort(443, port_matrix=True, parent_zone=439),
    ZonePort(614, dest_id=438, port_matrix=True),  # Pledge Grove
    ZonePort(446, encounter_id=114),  # Route 20
    ZonePort(517, dest_id=436, port_matrix=True),  # Cave of Being
    ZonePort(444),  # Floccesy Ranch
    ZonePort(445, port_matrix=True, parent_zone=444, encounter_id=115),
    ZonePort(448, encounter_id=116),  # Virbank City
    ZonePort(449, port_matrix=True, parent_zone=448),
    ZonePort(450, port_matrix=True, parent_zone=448),
    ZonePort(451, port_matrix=True, parent_zone=448),
    ZonePort(452, port_matrix=True, parent_zone=448),
    ZonePort(454, port_matrix=True, parent_zone=448),
    ZonePort(456, encounter_id=117),  # Virbank Complex
    ZonePort(457, port_matrix=True, parent_zone=456, encounter_id=118),
    ZonePort(566, dest_id=447, port_matrix=True),  # Pokestar Studios
    ZonePort(584, dest_id=453, port_matrix=True, encounter_id=119),  # Nature Preserve
    # ZonePort(00000, dest_id=000, port_matrix=True, parent_zone=00000, encounter_id=00000, include_map_replace=False),
    # ZonePort(00000, dest_id=000, port_matrix=True, parent_zone=00000, encounter_id=00000, include_map_replace=False),
    # ZonePort(00000, dest_id=000, port_matrix=True, parent_zone=00000, encounter_id=00000, include_map_replace=False),
    # ZonePort(00000, dest_id=000, port_matrix=True, parent_zone=00000, encounter_id=00000, include_map_replace=False),
    # ZonePort(00000, dest_id=000, port_matrix=True, parent_zone=00000, encounter_id=00000, include_map_replace=False),
    # ZonePort(00000, dest_id=000, port_matrix=True, parent_zone=00000, encounter_id=00000, include_map_replace=False),
]
