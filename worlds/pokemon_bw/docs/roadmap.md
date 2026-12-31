# Roadmap for Pokémon BW AP

The "barely working" version will still be playable to goal, so it will start with 0.1.0.

Most bigger features will increase the version by +0.1.
<br>However, do not confuse that with semantic version naming: `major.minor.build`
<br>Versions before 1.0.0 though can have small feature additions in +0.0.1 updates.
<br>This can lead to some features not being listed for that version.

Version 1.0.0 will happen when certain important features are implemented.

The content of future updates used to be predetermined, but various circumstances 
resulted in that not really being followed, so it was changed to "whatever I wanna do next".

## What features are **not** planned to be implemented

- Shopsanity (due to technical limitations)
- Co-op event sync

## Road to 1.0.0 (Required for core)

### 0.1.0: First version

- Options
  - Goals: Ghetsis, Alder, Cynthia, Cobalion, TM/HM hunt, Seven sages, Legendary hunt, Pokémon master
  - Version: Black, White
  - Shuffle Badges: No, shuffle between leaders, leaders can have any "badge", anywhere
  - Shuffle TMs/HMs: Shuffle between NPCs, shuffle HMs to gym leader rewards, NPCs can have any "TMxx" or "HMxx", anywhere
  - Dexsanity (only vanilla encounters)
  - Season control
  - Modify item pool: Useless key items, Useful fillers, Ban bad items
  - Modify Logic: Require Dowsing Machine
  - Reusable TMs
- Rom changes
  - Change roadblocks
  - Make evolution items obtainable somewhere
  - Remove trade and time based evolutions
  - Static encounter, gift, and trade resetting
  - Vanilla items don't get added to the bag
  - Gym leaders setting a custom flag instead of checking for the badge
  - Rage Candy Bar and fossils as key items
- QoL
  - Rom updates
  - Optional re-patch skipping
  - UT map tracker

### 0.2.0: Important backwards-compatibility-breaking changes

- See title

### 0.3.0: Actual randomization

- Options
  - Wild pokémon randomization
    - Also enables full dexsanity
  - Trainer pokémon randomization
  - Adjust levels
  - Encounter Plando
  - Master Ball seller (OptionSet), random cost in range if multiple
    - N's Castle
    - Cheren's mom
    - PC
    - Undella Mansion seller, always offering with a random price
    - Cost: Free
    - Cost: 1000
    - Cost: 3000
    - Cost: 10000
  - All pokémon seen (added in patch)
  - Modify Encounter Rates (added in patch)
  - Experience Multiplier (added in patch)
  - Plugin system (added in patch)
- UT auto-tabbing (added in patch)

### 0.4.0: Advanced Dataplandosanity

- Modify Levels option
  - Simple method, shown on Webhost
  - Advanced method, more capabilities
- Funny dialogue
- Text Plando
  - Text extractor setting in patching process
- Dexsanity plando (custom behavior of the Dexsanity option)
- More modifiers
  - Randomize Wild Pokémon
    - Prevent overpowered pokémon
    - Prevent bad early pokemon
    - Dungeon 1 to 1
    - Global 1 to 1
  - Randomize Trainer Pokémon 
    - Prevent overpowered pokémon
    - Evolve when possible
    - Force fully evolved
    - Type themed
    - Themed gym trainers
    - Shuffle gym leader types
    - Rivals keep starter
- Randomization Blacklist
  - Wild pokémon
  - Trainer pokémon
- Stats randomization
  - Base stats
  - Evolutions
  - Types
  - Catch rates
  - Levelup movesets
  - TM/HM compatibility
  - Egg groups
  - Egg species
- Stats plando (with all randomizable stats at that time)
- Replace Evolution Methods option
- Combined goals
- An NPC in Accumula Town telling you some information about the world
- Filler Items Blacklist option
- Move data randomization
  - Move power
  - Move type
  - Move accuracy
  - Move category (only Physical <-> Special)
  - Move pp
  - Type effectiveness chart
- Move data plando (with all randomizable data at that time)
- Dexcountsanity
- Seensanity
- Seencountsanity
- Formsanity
- Formcountsanity
- Shinysanity
- Shinycountsanity
- Shinyformsanity
- Shinyformcountsanity
- arm7 expansion (required for advanced assembly)
- Shiny rate ingame option
- Forget HMs without Move Deleter
- Scripting system (required for many other features)
- Dynamic choice in Game Version option
- Trainer rebattling
- Statics randomization
  - Starter
  - Gifts
  - Legendaries
  - Other statics

### 0.5.0: TBD

- Gendersanity
- Gendercountsanity
- Shinygendersanity
- Shinygendercountsanity
- Trade pokémon randomization
- Expand plugins to client
- Proper plugin options
- Decrease trainer eyesight
- Remote script
  - On-screen items receiving
- Disable certain location groups
  - Hidden items (only filler)
  - Field items (will put all min_once items into them and, if there's still some space, other fillers)
  - Abyssal Ruins (only filler)
- BW2 maps backport
  - More encounter maps+slots
  - Requires BW2 ROM while patching
- Dowsing Machine as a forced requirement for hidden items
- Customize roadblocks and overworld
  - Enabling/Disabling all roadblocks
  - Extra cuttable trees
  - Sudowodo trees
  - Rock Smash rocks
  - Something with the badge gates
  - Something needed to cross quicksand in relic castle
  - Massive ocean that connects route 18, Liberty Island, and Undella Town
  - Relic Castle floors and maze rooms
    - Enable encounters on more maps
    - Enable seasonal encounter splits on more maps
- Fly unlock rando
- Free/Town Map fly unlock
- DeathLink

### Required for 1.0.0

- Options:
  - Goals: Regional Pokédex, National Pokédex, Custom Pokédex
  - Trainersanity
  - Seen count checks modifier, e.g. Prof Juniper TM rewards
  - Fan club chairman levels checks modifier

### Stuff that would be nice to have in 1.0.0

- Options:
  - More trainer pokémon randomization modifiers
    - Prevent bad early pokemon
    - Rivals take from box
    - N uses pokemon from nearby
    - More or less per trainer
  - More statics rando modifiers
    - Force unique
  - Trainer pokémon plando
  - Static pokémon plando
  - Adjust encounters (like Adjust levels, but with species, based on base stats, mostly just devolve)
  - Synced encounter tables
  - More encounter tables and seasons using behavior+flags editing
  - Ingame options (things changeable in PC, moving Experience modifier here)
  - Randomize trainer prizes
- Reducing encounter slots in Modify Encounter Rates
- Merging seasonal tables into season-independent tables when season control is vanilla
- Xtransceiver being required to see certain story sequences (with some of them giving items)
  - Also, dynamic Xtransceiver item that automatically adds the correctly gendered version to the game
- Castelia badge info NPC giving hints to in which game the badges are
- Expanding BW2 Backport
  - More new maps
  - Updating existing maps
  - Altered logic in some maps

## Post-1.0.0 stuff

- Options
  - Stats randomization
    - Abilities
    - Gender Ratio (+ limit)
    - Move tutor compatibility
    - Held items
    - Pokémon names
  - Move data randomization
    - Move names
    - TM/HM content
  - More sanities:
    - Trashsanity
      - Option to randomly add trash cans at random places
    - MetLocationsanity
    - Visitsanity
    - TMHMsanity
    - TMHMCountsanity
    - TVsanity
    - Entralinksanity
      - Receiving certain amounts of pass orbs spawns pokémon into the entra forest
      - Catching those pokémon grants location checks (independent of Dexsanity)
    - Spindasanity
      - Finding a certain coordinate of any spot => just 256 locations
      - Count amount of in-logic encounter tables for catching spinda and bind logic to how many spinda places you can access
  - Fairy type
  - Levelup curve modifier
  - Door shuffle
  - Connections Plando
  - Shuffle roadblock requirements
  - Original content
    - Story scenes
    - Community-made trainers + teams
    - Types
    - Berry fields
    - Spinning puzzles
    - New statics on BW2 maps
    - Ingo&Emmet fights
    - Extra Alder fight in his house (with b2w2 backport enabled)
  - Trainer randomization (i.e. what trainer you're actually battling against)
    - With plando capabilities
  - Boss Fight Plando (gym leaders, elite four (first+second run), Alder, N (N's Castle), Ghetsis, Cheren/Bianca (postgame))
    - Sounds kinda unnecessary, but is intended as a concept for the core PlandoBosses option
  - Story fight Plando (Cheren, Bianca, N, ...)
    - Maybe make it a part of Boss Fight Plando
  - Wonder trade
  - Multiworld gift Pokémon, custom option
    - simple number for random species of that amount
    - "themed webhost" for same amount as worlds (without own) using the world's webhost theme
    - "themed game" for picking a species based on the name of the world
    - "themed player" for picking based on player name
    - list of dex numbers or species names for custom list
    - adding "mystery" to themed choices, as a list entry, or making the simple number a string with "mystery" included makes the species being given as eggs (+ item name)
  - Phenomena activation (vanilla, any badge, Striaton Gym, always)
  - BGM randomization
  - Cutscenes shortening
  - Dust cloud hunt (dust clouds have a chance to give a check)
  - Sprite shuffle
    - Overworld NPCs
    - In-battle trainers
    - Animated pokémon
  - Higher chance of encountering uncaught species
  - Multiple encounter rates tables
  - More goals:
    - Rivals goal
    - Trash hunt goal
  - Many QoL things that require assembly to make them toggleable
- Offline singleplayer
  - i.e. generating a single world will produce a romhack playable without connecting to a server
  - Some features will require some special handling using variables, e.g. Dexsanity
- Display other players and item names ingame
- Universal language support
- Traps
- Collected field items removal setting
