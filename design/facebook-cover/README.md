# Facebook cover: FINAL = concept 1, v011 (Dec 25, 2026)

One cover per Pinterest reference, built from the user's real photos. 
**The user picked concept 1** and asked for the labels above each picture to be like concept 4, so the times became
role titles; then (v006) the user asked for concept 1's own text style back: bold Archivo line + handwriting. Titles: Growth Strategist, OutputDM Founder, Brand Builder, After Hours Musician
(concept 4's fifth title, E-commerce Operator, has no figure here). Final: `out/cover1_v011.png` and
`out/upload/cover_1_FINAL_v011.jpg`. Concepts 2-6 stay at v004.
v007: the user replaced the founder portrait (turtleneck) with the smiling brown-jacket photo (`cut8`).
v008: the Growth Strategist portrait (blazer mirror selfie) became the red-light selfie (`cut4`, made by `tools/fix4.py`).
v009: the user swapped two portraits: leather jacket (`cut9`) = Founder, brown jacket (`cut8`, smaller) = Brand Builder.
v010: Growth Strategist = the grey hoodie selfie (`cut7`). 
v011: Growth Strategist = brown jacket (`cut8`), Brand Builder = turtleneck (`cut3`); the hoodie is out. Order now:
brown jacket, leather jacket, turtleneck, guitar.

No generator touched the face: portraits are cut out of the original photos; only empty rooms, objects and textures
are generated. The repo is PUBLIC, so photos, cutouts (`assets/cut*.png`, `assets/live.jpg`) and `out/` are gitignored
and exist only on the Mac. Ask the user before committing them.

- Master 3280 x 1440 (820 x 360 at 4x): `out/cover1..6_v004.png`; upload size 1640 x 720: `out/upload/*.jpg`
- Layout: `covers.html?c=1..6` (`&safe` draws the safe zone). Render: `./render.sh v005 [concept ...]`. Text check: `./check.sh`
- Cutouts: `tools/mask.swift` (Apple Vision) -> `tools/cut.py` -> `tools/fix.py`; plates: `tools/key.py`, `tools/plates.py`

## Palette and fonts
From the LinkedIn cover: ink #14110F, paper #F3F1ED, deep orange #C2500A, amber #FFB24A, orange #FF8A1F. Oranges are for
fills and large type; small orange text on white uses #A8430A. Body font Figtree; display font per reference:
1 Archivo (mixed widths) + Nothing You Could Do, 2 Figtree, 3 Bodoni Moda, 4 Bebas Neue, 5 Outfit + Space Mono,
6 Cinzel + Mrs Saint Delafield. All Google Fonts.

## Concepts (coordinates in the 820 x 360 canvas; safe zone x 90-730, y 24-336)
| # | Reference -> direction | 80 % business | 20 % music | Safe zone | Outer bleed |
|---|---|---|---|---|---|
| 1 | shAwtnzcD: torn cutouts, red edge -> brand orange, four roles | brown jacket, leather jacket, turtleneck; "I BUILD BRANDS" | the fourth figure is the musician, on guitar; waveform strip | role titles y 25-87; figures x 142-724, y 58-252; title y 260-298; name line y 309 | plaster wall, waveform strip x 38-60, peeled patch |
| 2 | 31jgUTNgW: white grid, duotone tiles, big face, colour figure | big portrait, standing figure, laptop, boardroom, parcels | live-singing tile; the mark is a radial sound wave | name x 91-277, y 124-240; face x 292-486; figure x 477-647; tiles x 300-730 | white only |
| 3 | 56wDXYoY2: magazine cover, crowd at a desk -> the same man five times | laptops, coffee, papers, five work looks; "FOUNDER" | headphones on the desk, guitar by the wall | masthead y 24-122; heads y 96-220; laptops x 92-728; text y 303-328 | wall, desk ends, guitar x 38-97 |
| 4 | 5tzVapupl: noir film poster, five panels | four panels: Builder, Strategist, Founder, Operator | fifth panel: Musician, singing, behind the one orange line | panels 5 x 128 px; labels y 28-57; faces y 66-254; name y 252-299; brands y 299; line y 316 | black |
| 5 | 2Xkh2DGbp: paper collage, colour figure, orange block | colour portrait; laptop, boardroom, portrait, parcels; "GROW DAILY" | live tile, circled "Music, 10PM" | portrait x 288-505, y 28-300; tiles x 130-652; block x 318-705, y 262-318 | paper, orange glow |
| 6 | 4fNByPwmb: white paper, gold award, B/W tiles | blazer in colour, leather jacket, boardroom, laptop, gold plaque | guitar tile that breaks its frame, gold waveform | figure x 307-516, y 36-336; tiles x 222-687; plaque x 90-218; signature x 566-726 | paper, gold rules |

Invented copy to confirm: role names in 1 and 4, "Grow daily" and "Music, 10PM" in 5, "The Zarkhaiz Issue" in 3.

## Plate prompts (every one also said: no people, no text, no logos)
Made with Gemini through the muse-vps bridge (codex failed there: its configured model is rejected).
- `studio.png`: straight-on eye-level editorial photo of an empty warm greige studio, plaster wall, two thin shelves with
  ceramics, off-white desk across the full width in the bottom 28 %, acoustic guitar on a stand far left, soft window
  daylight from the upper left, muted beige grading, fine grain, 21:9 (the shelves are painted out in `plates.py`)
- `desk_props.png`: the same desk on flat #00FF00; laptop from behind, papers with a takeaway cup, black over-ear headphones, second laptop
- `laptop.png`: moody three-quarter laptop on a dark desk at night, abstract amber growth chart, shallow depth of field, 3:2
- `boardroom.png`: empty modern boardroom at dusk, long dark table, leather chairs, notebook, out-of-focus city lights, 3:2
- `parcels.png`: packing table, plain kraft boxes, tape dispenser, tablet, directional side light, high contrast, 3:2
- `night.png`: late-night home studio desk, headphones, audio interface, condenser microphone, one amber lamp, 3:2
- `guitar.png` (spare): black acoustic guitar body, sound hole and strings, warm amber side light, 3:2
- `plaster.png`: flat scan of an old off-white plaster wall, speckle, scratches, thin crack, peeled patch at the right edge, 3:2

## Limits
Selfies 5, 6 and 7 carry their app's grain; the live photo is small (853 x 1280), so panel 5 of concept 4 is the softest face.
The story text on photos 5-7 was retouched out. The photographer's mark on the live and brown-jacket photos falls outside
the crop: credit the photographer in the post. Not tested as an uploaded cover on Facebook.
