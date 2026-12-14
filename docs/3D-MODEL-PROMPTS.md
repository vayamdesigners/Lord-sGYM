# 3D models: what is worth generating, and the prompts

## The short version

The site does not need any extra 3D model to launch. The body scan figure is generated in code and morphs smoothly between overweight, skinny-fat, underweight and fit, for a man and a woman; it is drawn as a holographic scan (neon rim, contour lines, scan beam), so any replacement mesh gets the same look automatically.

AI 3D generators (Meshy, Tripo, Rodin, Luma Genie) make each model as a separate mesh with its own vertex layout. Two separate meshes cannot morph into each other; you can only fade one out and the other in. So generating "an obese man" and "a fit man" separately would make the drag interaction worse, not better.

If the client wants a more realistic body later, the right route is one human mesh with shape keys, not AI generation.

## Route A (recommended upgrade): a realistic body with shape keys

Tools: Blender (free) with the MPFB2 add-on (free, MakeHuman inside Blender).

1. Create one base human in MPFB2: neutral A-pose, arms about 20° away from the body, simple underwear or a plain fitted base suit, no hair or a short cap.
2. Add four shape keys on that same mesh, named exactly `heavy`, `lean`, `soft`, `fit`, using MPFB2's weight, muscle and proportion sliders:
   - `heavy`: weight high, muscle low, belly and face fuller
   - `lean`: weight low, muscle low, narrow shoulders
   - `soft`: weight medium-high around the belly, muscle low, thin arms
   - `fit`: weight low-medium, muscle high, broad shoulders, narrow waist
3. Decimate to 15,000 to 25,000 triangles, apply the A-pose, delete the armature.
4. Export glTF binary (`.glb`) with "Shape Keys" ticked, Y-up, metres. Leave Draco compression off; it can drop or break shape keys, and I will compress the file for the web myself.
5. Do this once for a man and once for a woman. Send both `.glb` files and I will swap them into `site/js/body3d.js` (it is only used on the body-scan page) (same morph names, so the page logic stays the same).

Target size: under 4 MB per file before compression.

## Route B: equipment models (optional, for future pages or a loader)

Not used in this build. If you generate them, use these settings in Meshy or Tripo, then export `.glb`.

Export spec for every model: single mesh, real-world scale in metres, Y-up, origin at the centre of the base, under 15k triangles, PBR textures at 1024 px, no Draco (I compress for the web), under 3 MB.

**Hex dumbbell**
> A single hexagonal rubber-coated dumbbell, 20 kg, matte black rubber heads, knurled steel chrome handle, clean hard-surface model, game-ready low poly, PBR materials, isolated object, no floor, no background, front three-quarter view.

**Olympic barbell with plates**
> Olympic barbell, 2.2 m knurled steel bar with chrome sleeves, loaded with one 20 kg bumper plate on each side, plates matte black with gold lettering, clean hard-surface model, low poly game asset, PBR, isolated, no background.

**Bumper plate (matches the site's motif)**
> A single 20 kg rubber bumper plate, matte black with a thin gold rim (#E2B547) and gold lettering, raised ring around the centre hole, steel centre hub, crisp edges, low poly, PBR, isolated, no background.

**Kettlebell**
> A 16 kg cast iron kettlebell, matte black powder coat with a smooth handle, clean model, low poly game asset, PBR, isolated, no background.

**Flat bench**
> Commercial gym flat bench, black padded vinyl seat, matte black steel frame with gold accents, rubber feet, clean hard-surface model, low poly, PBR, isolated, no background.

## Route C: AI-generated bodies (only if the client insists)

These will crossfade, not morph. Same spec for each so the fade lines up.

> Stylised faceless mannequin, full body, standing in a neutral A-pose with arms 20 degrees from the torso, feet shoulder-width apart, facing forward, smooth matte surface with no clothing detail, no hair, watertight single mesh, quad topology, 20k polygons, realistic proportions, [BODY TYPE].

Replace `[BODY TYPE]` with one of: `obese adult man with a large belly`, `very thin underweight adult man`, `skinny-fat adult man with a soft belly and thin arms`, `athletic muscular adult man with broad shoulders and a narrow waist`, and the same four for an adult woman.

## What would help the site more than 3D models

1. A portrait of Coach M. Vamshi Krishna (the coach section shows the badge until then).
2. Scans or clear photos of his certificates.
3. A 10 to 15 second vertical clip of the gym floor in use (it becomes a muted loop on "The floor").
4. Sharper photos of the gym: the current ones are 1152 px wide and soften on large screens.
