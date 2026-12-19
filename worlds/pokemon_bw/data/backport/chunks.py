from . import ChunkPort

chunk_ports: list[ChunkPort] = [
    ChunkPort(0, 0, 427, True, (  # Aspertia City
        (1, 22),
        (1, 23),
    )),
    ChunkPort(0, 0, 437, True, (  # Route 19
        (2, 21),
        (1, 21),
    )),
    ChunkPort(0, 0, 439, True, (  # Floccesy Town
        (3, 21),
        (3, 20),
    )),
    ChunkPort(0, 0, 444, True, (  # Floccesy Ranch Outside
        (4, 19),
    )),
    ChunkPort(0, 0, 446, False, (  # Route 20
        (7, 25),
        (7, 24),
        (8, 25),
        (8, 24),
    )),
    ChunkPort(0, 0, 448, True, (  # Virbank City
        (7, 20),
        (6, 20),
    )),
    ChunkPort(0, 0, 456, True, (  # Virbank Complex Outside
        (6, 21),
    )),
    ChunkPort(0, 0, -1, True, (  # Non-zone chunks in southwestern part of the region
        (3, 19),
        (4, 22),
        (5, 22),
        (3, 19),
        (5, 19),
        (6, 19),
        (7, 19),
        (7, 21),
        (8, 21),
        (8, 20),
    )),
    # ChunkPort(00000, 00000, 00000, True, (
    #     (0000, 0000, 0000, 0000),
    #     (0000, 0000),
    # )),
    # ChunkPort(00000, 00000, 00000, True, (
    #     (0000, 0000, 0000, 0000),
    #     (0000, 0000),
    # )),
]
