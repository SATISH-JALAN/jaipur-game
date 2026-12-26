# Jaipur, an open city

Walk, drive, trade and get into trouble in the old city, through a year of festivals. Or explore one kite day from above. Ten missions against the man who wants to turn the lane into a car park, races, stunts and a Well of Death. Twelve people and six lines of a letter for quieter days.

    npm install
    npm start        # http://localhost:5180
    node tools/check-story.mjs     # checks that every clue can be found
    node tools/check-physics.mjs   # measures how each vehicle drives, brakes, corners, crashes and floats
    node tools/check-bodies.mjs    # measures how people fall

- `src/story.js`: every person, routine, line, clue and place. Edit this to change the story.
- `src/heroes.js`: the twelve modelled people and their movement.
- `src/city.js`, `src/kit.js`, `src/hawa.js`: landmarks and bazaars.
- `src/life.js`: crowd, kites, pigeons, lanterns. `src/sky.js`: sun, sky, fog. `src/sound.js`: street sound and volumes.
- `src/main.js`: camera, interface, lights, rendering.

Open a moment directly with `?t=17.2&view=fort` (hour in decimals, place id from `story.js`).
Distances between landmarks are shortened. Directions and the sun's path are real. The people and the story are invented.

## Characters
The faces and hands are sculpted from MakeHuman's CC0 anatomy by the Python scripts in `tools/people/` and saved in `assets/people/`. Clothes are generated in `src/cloth.js` and `src/heroes.js`, the background crowd in `src/crowd.js`.
With the server running, open `http://localhost:5180/tools/studio.html?who=yusuf&act=talk&cam=0,1.5,1.1,.3` to look at one person up close.

## The crowd
Background people come in five kinds of dress (lehenga and odhni, sari, salwar kameez, kurta and turban, shirt and trousers) with eight faces, eight cloth patterns and eleven poses. Extras such as waistcoats, shawls, backpacks, glasses, phones and plaits are switched on per person. Everything is drawn from `src/crowd.js`; `look()` in `src/life.js` decides who wears what and `stand()` arranges people in groups.

- To rebuild the faces: `python tools/people/crowd.py assets/people` (about ten minutes), then `python tools/people/groom.py assets/people` once. Groom paints on top of the sheet, so do not run it twice on the same sheet.
- To look at them closely, open `/tools/crowd.html` (add `?walk=1`, `?kid=1` or `?far=1`).

## Surfaces, light and props
- `src/clouds.js` clouds marched through in 3D, `src/grime.js` cracks, stains and litter, `src/clutter.js` cables, pipes and cooling units.
- `src/surface.js` weathered plaster/stone/asphalt shader, relief made from the drawn façades, sky reflections for brass, silver and vehicles.
- `src/finish.js` contact shadows from depth, then the final colour grade.
- `src/props.js` market goods, leaves, lawn, and the scanned Poly Haven props (CC0) at the stalls. Small goods are drawn only near the camera.
- `.backup-v3/` holds the version before this pass.

## Water and planting
- `src/nature.js` lake (a small mirrored picture broken up by ripples), fountain, trees (neem, banyan, ashoka, date palm), bougainvillea, reeds, grass and hill scrub. All drawn in code, no outside assets.
- Only objects marked with `mirrored()` appear in the lake.
- `.backup-v4/` holds the version before this pass.


## The game (`src/game/`)
- `phys.js` solid world and the fixed 60-a-second step (Rapier, Apache-2.0). Shapes come from `solid` in `src/util.js` and `city.foot`; only those within about 75 m exist at once.
- `drive.js` vehicles: springs and dampers, load on each wheel, tyre slip, engine, gears, brakes, leaning scooters, water. No graphics, so it can be tested from the command line. All tuning is in `SPEC`.
- `body.js` falling people: ten jointed parts each, at most six people at once. `fx.js` smoke, skid marks, dents, glass, splashes.
- `player.js` walking, climbing, swimming, driving and the camera. `kite.js` flying and cutting. `loose.js` things you can knock over, carry, throw and break.
- `folk.js` names, jobs and moods. `lines.js` everything people say. `town.js` goods, prices, places and paid work.
- `law.js` witnesses, officers, jeeps, roadblocks. `days.js` the calendar, weather and festivals. `hud.js` screen, map, keyboard, gamepad, touch.
- `thin.js` draws only what is near you. `game.js` ties it together and saves to this browser under `jaipur-life`.
- `src/traffic.js` the traffic loop, from the lake end to Jawahar Circle. `src/civic.js` police station, garage, clinic, home and the road to Nahargarh.
- `tools/play-check.js` robot tests for the browser console: `T=await import('/tools/play-check.js'); await T.begin(); await T.checks.shops()`. It turns saving off, so reload afterwards.
- Dates are for 2027. Teej and Eid are estimated from the moon.
- `.backup-v6/` holds the version before the game.

## Voices
- `src/voice.js` plays recorded lines from where the speaker stands. The recordings are in `assets/voice/<voice>/`, named by a hash of the text, so **changing a line in `lines.js` or `story.js` means recording it again**. Until then that line shows as text.
- To record: get `kokoro-v1.0.onnx` and `voices-v1.0.bin` (about 350 MB, not included here), then `node tools/voice/lines.mjs > lines.json`, `python tools/voice/record.py <model folder> lines.json assets/voice 0 1`, `node tools/voice/index.mjs lines.json`. Only new lines are recorded. `accent.py` holds the Indian pronunciation rules.

## Music
- Seven original pieces made by `tools/music/make.py` (needs numpy, scipy and ffmpeg). `python tools/music/make.py assets/music day` makes one. `src/music.js` picks by hour, festival, driving and chases.
- `.backup-v7/` holds the version before physics, voices and music. `.backup-v8/` holds the version before the south of the city, the new vehicles and the story missions. `.backup-v9/` holds this version.

## The fun of it
- `src/game/missions.js` the ten story missions. `STORY` holds the words, places and pay; `RUN` holds what happens. Lines are voiced, so record them again after changing them.
- `src/game/events.js` six street races, the chai rush, the pot run and the Well of Death, with their medals. Race routes are in `RACES`; `steerer` is the racing driver. `node tools/check-wall.mjs` checks that the Well of Death is fair.
- `src/game/fun.js` izzat (respect) levels and what they open, stunts and combos, boost, ramp records, daily goals, golden kites and shares that pay every morning.
- `src/game/glass.js` the painted screen: dial, medals, posters, combos. No image files.
- `src/south.js` everything south of Sanganeri Gate: the avenue, Albert Hall, the fair, the towers, the metro, the building site, Jawahar Circle and Patrika Gate, and `RAMPS`.
- `src/vehicles.js` ten vehicles. See them at `/tools/showroom.html`.
- In the console after `T.begin()`: `T.checks.story()` plays all ten missions, `T.checks.rivals('fort')` checks that the other drivers finish.
