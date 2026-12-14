# Important stuff

for main branch:
- tmhm hunt lady says hm01 is missing when it's any of tm 93-95
- more npcs onto the aphone
- battle girl on tubeline bridge disappears when black empoleons are there
- dex syncing between clients playing the same slot
- palex report of mesprit being caught but never put into datastorage for tracker
- meloetta pirouette also sets form flag for aria form
- encounter plando has conflicts with slots merging modifiers
- wild rando copy slots should not take from head, but instead the head and any plando'd slot should write the species into the group
- encounter plando multiple maps and methods at once to reduce boilerplate in yaml

apworld
- cheren on route 4 logic is missing gym defeat requirement
- bianca in castelia gate logic is missing gym defeat requirement
- cheren on route 5 logic is missing gym defeat requirement
- cheren on route 10 logic is missing gym defeat requirement
- cheren on TwMntn Entrance logic is missing gym defeat requirement
- dreamyard plasma grunts logic is missing plasma fight event requirement, which itself is missing door-shuffle dependant fennel event
- driftveil bianca item is missing the IF(shuffled_doors, ...)
- rework sphere scaling
- region connections rework
- Expand plugins to client
- Proper plugin options
- import plugin packages and classes while the main apworld itself is getting imported
- Proper patching cache, which is also provided to plugins
- encounter logic rework using logicmixin
- BW2 maps backport
- improve patching system with caching
- Make map-related names consistent across all parts of the apworld
- Customize roadblocks and overworld
  - Enabling/Disabling all roadblocks
  - Extra cuttable trees
  - Sudowodo trees
  - Rock Smash rocks
  - Something with the badge gates
  - Something needed to cross quicksand in relic castle
  - Massive ocean that connects route 18, Liberty Island, and Undella Town
  - Relic Castle floors and maze rooms

rom
- re-enable bianca walk in Nuvema cutscene
- remove victini shiny lock
- waking up the desert resort statues says "It was a Darmanitan" -> Change to actual pokemon name
- relic castle worker that sends you back down to sand filled room once you reached that at least once

both
- Decrease trainer eyesight
- Trade pokémon randomization
- Insert code into AP menu hook, that waits for a variable being set to a script id and execute that script id
  - keep executing while id in variable, the script itself needs to remove it
  - used for receiving items, deathlinks, traps
- Disable certain location groups
  - Hidden items (only filler)
  - Field items (will put all min_once items into them and, if there's still some space, other fillers)
  - Abyssal Ruins (only filler)
  - Trainer prizes (only filler)
  - Excluded locations (always enabled, only filler)

# Not urgent

- gym leader scripts control traded obedience level?
- wingull grams overworld item not disappearing
- extended location hint for challenge rock
- a way to check whether map or fly menu is opened, used for switching to ow map in UT
- Running shoes as an item, making mom cutscene on route 2 a check
- fill more funny dialog
- reload_key_items sometimes has index out of range error
- items receiving in client has rare cases of recursion errors
- specialized unittests for rando modifiers
- make client use static game data pointers
- correlate mods in move data rando not working? => Special unit test cases
- trainer flags setzen lassen wo es in den scripts fehlt und dann besiegte trainer IDs ins datastorage
- any options with custom code should bundle error messages instead of raising immediately
- add funny text "your free trial has ended" to old man in Striaton
- add nested randomness to plando values
- rom script changes, some to comply with regions rework:
  - inject item receiver into code that executes AP menu script
  - Go Home button (only after all rom changes listed below are implemented)
  - ############################
  - various events force-teleporting you should be removed
  - cheren+bianca after ghetsis in nuvema town are set to in front of the lab if not triggered immediately
  - accumula guards send you both ways
  - move striaton gym guide a bit south
  - striaton parcel man send both ways
  - route 3 line of pokemon, cleared after wellspring cave events
  - make n in nacrene trigger independently of nacrene stuff, but together with cheren
  - pinwheel shadow triad member send both ways
  - move rumination field rocks a bit
  - relic castle 1f worker send both ways
  - relic castle chased grunt running towards all entrances
  - driftveil cheren and clay scene talking as alternate trigger
  - add more clerks to driftveil gym entrance
  - cold storage container blocking line of new grunts until triggering cheren in building near container
  - add traffic cones to mistralton gym entrance
  - both icirrus city scenes by trigger
  - dragonspiral rocks inside, cleared after bryce fight
  - fix route 9 infielder script
  - add rocks to challengers cave entrance
  - remove giant chasm warps to snow
  - opelucid juniper by trigger
  - triggers in badge gates that push you down
  - remove closing doors in league
  - add rock on landing stage that is cleared exactly when champion room is messed up
  - some way to still get back to landing stage from champion room after champion room is repaired

# Single reports, cannot recreate, need to wait for more reports

- not receiving key items?
- scientist nathan no text after battle?
- ranger claude talking french after battle?
- Some hidden items are not checkable immediately?
- grunt in pinwheel forest with vanilla dragon skull not talking anymore after obtaining the dragon skull
- stone grunts not disappearing?
- sequence break problem with npcs not moving, see channel
- incredibly low catch chances? idk how that could be related to the apworld in any way
- plando items having issues? plandoing basic badge into abyssal ruins sometimes raises fillerrors about this item not being placeable
- liberty garden blackscreen
- one case of goal not triggering reported in sync
- master ball seller not showing up again?

# Spreadsheet and sync bugs list because I don't know where else to put them

- https://docs.google.com/spreadsheets/d/1nTE-zLKvLuS_o0_4VnhBtydn03_-O1f130813sLqzuY/edit?gid=0#gid=0
- https://docs.google.com/spreadsheets/d/1N6PfSe9zIasQOXFInW-dh5KCmem-PrmYzQROAqqA0SA/edit?gid=0#gid=0
