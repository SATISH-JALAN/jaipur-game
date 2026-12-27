# Asset list and licences

## In the project
| Folder | Source | Licence | Credit required |
|---|---|---|---|
| assets/polyhaven/textures (16) | https://polyhaven.com | CC0 | No |
| assets/polyhaven/hdris (5 skies) | https://polyhaven.com | CC0 | No |
| assets/polyhaven/models (18 props) | https://polyhaven.com | CC0 | No |
| assets/audio/bells_ambience.ogg, bell_strike.ogg | Wikimedia Commons, by "stephan" | Public domain | No |
| assets/characters/kenney-blocky (18 characters) | https://kenney.nl, via OpenGameArt | CC0 | No |
| assets/characters/quaternius-human | Quaternius, via OpenGameArt | CC0 | No |

Re-download the Poly Haven set: `node tools/fetch-polyhaven.mjs assets/polyhaven`

## Reference only - do not ship
`references/` holds Wikimedia Commons photos used to study shape and colour.
Individual licences have not been checked. Origins are in `references/SOURCES.txt`.
Pinterest pins, if used, are also reference only.

## Shortlist: Sketchfab (CC Attribution, needs a Sketchfab login)
Not downloaded. Credit to the author is required. Quality not yet inspected.
| Model | Author | Faces | Link |
|---|---|---|---|
| Low Poly Autorickshaw aka TukTuk | Nirmal.Justin | 4,800 | https://sketchfab.com/3d-models/none-c7c87455ad014b3f9fc8c9fb2d164a61 |
| Autorikshaw - Indian Tuk Tuk | bhagathartworks | 8,128 | https://sketchfab.com/3d-models/none-5775d012693741008acff9dad410e92d |
| Tea_stall | ProfoundTray1711 | 7,008 | https://sketchfab.com/3d-models/none-35bf0cfdd2e542ac9bfcfffba57194af |
| Vintage Copper Tea Boiler (Indian Style) | Praveen Kumar | 6,820 | https://sketchfab.com/3d-models/none-93f52b0eba8a42aea3bba2c67be1bfdf |
| Wooden Bench ( Indian Tea Shop ) | speeddroners | 1,024 | https://sketchfab.com/3d-models/none-6db49509430244d38b4f9aea5ab35f6e |
| Old jharoka | 3d Ghost | 2,292 | https://sketchfab.com/3d-models/none-b6f2f5c65e434572abce9243feb68fa9 |
| Jantar_Mantar | harshitojha3975 | 4,299 | https://sketchfab.com/3d-models/none-32e11934070c4da698870137a6585f68 |
| Low Poly Camel | Dylan | 4,192 | https://sketchfab.com/3d-models/none-e2571167e3d846e59769b61913f1de64 |

## What the first scene actually uses
Five Poly Haven textures: red_plaster_weathered, worn_asphalt, rectangular_paving, dry_ground_rocks, rock_face_03.
Buildings, kites, trees and signs are generated in `src/`; vehicles and people are built in Blender by the scripts in `tools/blender/`. The other downloads are spare for later.
Also used: three.js (MIT) and the Google Fonts Rozha One and Mukta (SIL Open Font License).

## Update, full city build

Shipped and used: the five Poly Haven texture sets listed above, `audio/bell_strike.ogg` (public domain), Rozha One and Mukta fonts.
All other sound is synthesised in `src/sound.js`. Buildings, kites and trees are modelled in `src/`, vehicles and people in Blender by our own scripts.
Downloaded but not used by the page: the HDRIs, the glTF props, `bells_ambience.ogg` and both character packs. They can be removed before publishing.
`references/` is for study only and must not be published.

## Update, detailed characters

Shipped and used: `assets/people/` (faces, hands, hair, skin and eye textures).
Built from MakeHuman's base mesh, face shapes and brown eye texture: https://github.com/makehumancommunity/makehuman (assets are CC0, no credit required).
Only MakeHuman's data files were used, not its AGPL program code. Skin, wrinkles, hair and henna are painted by the scripts in `tools/people/`.
To change a face, edit `tools/people/looks.py`, then run `bake.py`, `hands.py`, `eye.py` and `crowd.py` with `assets/people` as the argument.
`tools/studio.html` shows the characters on a plain floor.

## Voices and music
- Voices: synthetic speech made with Kokoro-82M (Apache-2.0, https://huggingface.co/hexgrad/Kokoro-82M) through kokoro-onnx (MIT). No real person was recorded or imitated on purpose. The model is not included.
- Music: written and rendered by `tools/music/make.py`. No samples or outside recordings.
- Gameplay video (`video/jaipur-gameplay.mp4`): recorded from the game by `tools/film`, with its own music from `tools/music/film.py`. No outside footage, music or sounds.

## Blender people (assets/bodies)
Arjun and Diya: built in Blender 5.3 with MPFB 2.0.18 by the scripts in `tools/blender/`.
- Body, face shapes, skins, eyes, shirt, trousers, shoes: MakeHuman system assets, CC0. Brows and lashes: Mindfront packs, CC0. Diya's flats: Margaret Toigo, CC0. https://static.makehumancommunity.org/assets/assetpacks/index.html
- Motion: Quaternius Universal Animation Library (standard), CC0. https://opengameart.org/content/universal-animation-library
- Made here: hair, braid, choli, lehenga, dupatta, jewellery, all prints.
The CC-BY hair pack was downloaded but is not used.
`tools/real.html` shows them on a plain floor.

### The twelve story people, the crowd and the shop clothes
Same tools and the same CC0 MakeHuman assets as Arjun and Diya; all scripts are in `tools/blender/`.
- The twelve: `cast.py` (faces, builds, clothes), `skins12.py`, `b1.py`, `b2.py` (hair), `cloth12.py` (fabric pictures), `b3.py` (cloth is cut and dropped), `export12.py`, `ship12.py`, `marks.py`. Fabrics, hair and beards are made by these scripts.
- The crowd (`assets/people/street.bin`, `street.json`): `crowd12.py` refits the same garments, arms, hands and shoes to the crowd's shared skeleton. `faces8.py` puts MakeHuman's CC0 skins on the eight crowd faces (`crowd.jpg`).
- Shop clothes (`*_extra.glb`, `fab_*.jpg`): `extra.py` and `goods.py`.

## How the game stays fast
- `src/lod.js`: big still meshes are cut into 130 m blocks; people, vehicles and heavy things swap to lighter shapes with distance; shadows are always cast by light shapes.
- `src/finish.js`: corner shading, air and sun haze, colour, and edge smoothing with sharpening, all after the picture is drawn. By day the colour conversion happens in the same step.
- `tools/play-check.js`: `cost()` reports speed, `live(a,b)` compares two settings fairly by swapping them every second and a half.
- Kurtas: `export12.py` makes a `sit` shape for each one, laid over the lap; `src/bodies.js` blends it in as the thighs come up.

## Opening pictures (assets/title)
Three frames of the game itself, from the film recording: Hawa Mahal, Jal Mahal and the fair. Our own work.

## Vehicles (assets/vehicles)
All ten vehicles are our own work: built in Blender 5.3 by `tools/blender/veh/` (`bash tools/blender/veh/run.sh car taxi ...`). No outside models, logos or textures are used; names on them (Shaan, Bahadur, Swagat) are invented.
`riders.bin` holds the game's own people, seated by `tools/film/riders.js` and thinned by `tools/blender/veh/riders.py`.
Clouds (`src/clouds.js`), dirt, cracks and peeling paint (`src/grime.js`) are computed, not photographed.

## Narration of the gameplay film
Spoken by Google's Gemini 3.8 Flash TTS (free level), library voices `en-in-storyteller-7` (Kishan, who tells the story) and `en-in-storyteller-10` (Aarti). Words: `SCRIPT` in `tools/film/cut.js`; recorded, cut and fitted by `tools/voice/google.py`, which needs your own key in a text file outside this folder. No real person is imitated.
