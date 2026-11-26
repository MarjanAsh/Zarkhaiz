# Carousel B-roll concepts v001   status: WAITING FOR APPROVAL

Look (from the Neonbox Studios carousel, 7 slides): a 3:4 editorial poster. One person in a warm, moody studio
(tungsten desk lamp, mood-board wall, dark vignette), a big bold italic serif headline in lime-yellow at the top-left,
a small white sans subline under it, a small step label "0X / Name" at the top-right, and often a laptop showing a
store UI. Each card in the reel is 900x1200 px with 28 px rounded corners, a soft shadow and a lime hairline. It
slides in over the blurred, darkened talking head (3D card swipe, 0.35 s expo.out), holds 1.5-2.5 s, and flicks out.

| Card | When (out) | Label | Headline (Playfair Display Italic, lime) | Subline (Montserrat, white) | Scene / you |
|---|---|---|---|---|---|
| 1 | 6.6–11.8 s | 01 / Real Talk | From Someone Who Runs It. | E-commerce owner. Marketing agency. | You, chest-up, centred, warm key light from a desk lamp, store dashboard on a laptop in front |
| 2 | 15.0–18.8 s | 02 / Patience | Same Patience, Any Business. | Online ya offline, sabr utna hi. | You lit from the side, a large lime "SABR" set behind you as a typographic layer |
| 3 | 23.6–26.9 s | 03 / Process | It's A Whole Process. | Din nahi, process. | You beside a 5-step progress bar (01→05) that fills while the card is on screen |
| 4 | 38.5–43.4 s | 04 / How it works | SEO. Search. AI. | (one sub-card per phrase) | Fan of 3 cards: rank bars rising / a search bar typing "your store" / a chat bubble recommending a store. You on the first card only |
| 5 | 50.7–57.6 s | 05 / The Formula | Niyyat. Process. Tahammul. | your name / handle + CTA | Hero card like the carousel's last slide: you centred, arms relaxed, laptop on a desk in front, lime checklist ticks |

The sublines in Roman Urdu are placeholders until you pick the caption language. They only restate what you say.

## How your face gets onto the cards: pick one
**A. Local composite (my recommendation, free, nothing uploaded).** I take 3-4 clean frames of you from the clips
(eyes open, mouth closed, good angle), cut you out locally with `hyperframes remove-background`, and place the cutout
in a warm studio scene with a matching grade, rim light and vignette. Limit: you're always in the selfie pose from the
car (chest-up, red T-shirt), never holding a laptop or standing at a desk. The red T-shirt gets toned toward deep
maroon to fit the warm look.

**B. AI-generated editorial photos of you (closest to the carousel).** You in a tweed jacket at a desk, holding a
laptop, and so on, generated with a face-reference image model (Kie or Higgsfield, images only). This means **uploading
2-3 stills of your face** to that service, which your own rule ("never upload private footage") normally forbids, and it
costs credits. I'd state the exact cost and get your yes before any batch.

The studio backgrounds for option A come from text-only image prompts (no face, no footage sent), or are built locally
as Haikei-style SVG from the approved palette if you prefer nothing generated at all.
