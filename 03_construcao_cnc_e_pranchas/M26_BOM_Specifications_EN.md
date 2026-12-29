# MINUANO 26 (Version 3.0.2) — Construction Specifications, 16 Frames, and Master BOM

Complete set of **17 executive shop drawings (PDF + PNG)**, **2 1:1 CNC files (DXF)**, offsets table, and 3D CAD models in `03_construcao_cnc_e_pranchas/`:

| File | Technical Contents |
| :--- | :--- |
| `M26-HL.pdf` / `.png` | Complete Lines Plan (Profile, Half-Breadth, Body Plan) of the 3-cone developable hull ($K \equiv 0$) |
| `M26-frames1.pdf` / `.png` | Frames `F0, Q1, F1, Q2, F2, Q3, F3, Q4` dimensioned in mm with stringer notches |
| `M26-frames2.pdf` / `.png` | Frames `F4, Q5, F5, Q6, F6, Q7, F7, Q8 (36 mm)` dimensioned in mm |
| `M26-structure.pdf` / `.png` | Longitudinal profile (16 frames, max. span 950 mm), bottom plan (deviated stringers), and deck framing |
| `M26-appendages.pdf` / `.png` | Slotless twin keels (20 mm blade h=720 mm welded at 86.3° + 16 mm machined flange + G10 bed + solid machined SAE 1020 steel billet Ø180×1350 (217 kg, ZERO lead)) + Ø1¾" rudders |
| `M26-cadastes_e_fixacao_quilha.pdf` / `.png` | External zero-hole Q5/Q3 chainplates + internal 80×100 floor grid + G10 rigid bed & 6×6 Sikaflex groove close-up |
| `M26-quilha_corte_e_tarugo.pdf` / `.png` | 6-vertex 20 mm blade cutting (bow/stern cones) + solid SAE 1020 billet `Ø180×1,350` (`200/900/250`, `218 kg`) + 16 mm flange drilling |
| `M26-leme_corte_4pranchas_15mm.pdf` / `.png` | Four 15 mm plywood planks cutting layout, internal `Ø1¾"→Ø32` shaft, `3× 6×70×150` TIG spine, and pure NACA 0015 sections |
| `M26-leme_opcoes_madeira_B_C.pdf` / `.png` | Optional shaft-free 100% wood/fiberglass rudders: Option B (rounded skeg + `0°` vertical hinge + `45×100` transom post + 4 Ø5 mm Dyneema figure-8 lacings) & Option C (`6 mm` Pintle & Gudgeon) |
| `M26-leme_opcaoB_skeg_corte_tabuas.pdf` / `.png` | Option B 15 mm plywood cutting & bonding plan (skeg + `45×100` post + vertical blade flush at `z=-290`, post-`3× EBX300` bonding + `3× M8` Q8, real 2-sheet 15 mm nesting) |
| `M26-leme_usinagem_solda_50mm.pdf` / `.png` | Machining/TIG welding drawing: 316L `Ø1¾" (44.45→32 mm) h7/h8 × 1780` stock, POM bearings (`0.40–0.60 mm`), `≤ 0.05 mm` coaxiality, M12 tie-bar |
| `M26-popa_motor_plataforma.pdf` / `.png` | 36 mm transom Q8, Ø64 H7 bearings / Ø1¾" stock (`668 kgf`), 15 HP 25" XL vertical outboard rail (`-26.5 cm` DWL), and 2-level folding platform |
| `M26-mastro_aluminio_ferragens.pdf` / `.png` | 8 mm 316L mast step, UHMW plug + drains, 2 split 316L collars + compression tubes, sheave box, and `50 mm²` lightning cable |
| `M26-sailplan.pdf` / `.png` | Gaff sloop sail plan (`34.44 m²`) + seamless `Ø5½"×3/16"` aluminum mast (`6061-T6`/`6005A-T6`) + 5-stay rig |
| `M26-LO_Color.pdf` / `.png` | Color general arrangement interior layout (`1.95 m` headroom, port head & galley, starboard dinette & water/LiFePO4) |
| `M26-panels_hull.pdf` / `.png` | 3 developable 10 mm hull panels ($K \equiv 0$) dimensioned every 500 mm with 1:8 scarf lines |
| `M26-panels_deck_pilothouse.pdf` / `.png` | Deck, pilothouse, 10 mm window cutouts (side + front `620×450`), cockpit, and keel backing pads |
| `cnc_dxf/M26-LOFT.dxf` | 1:1 CNC master (mm) — 26 standardized layers, boolean notches + `R=4.5 mm` dogbones, 631 entities, **0 open polylines** |
| `cnc_dxf/M26-NESTING-2200x1600.dxf` | Real `2200×1600 mm` sheet nesting (**51 sheets**, parts `>2180 mm` split w/ 1:8 scarf / CL, **0 open polylines**) |

## 1. Unified Marine Plywood Sheet Schedule (`2200 × 1600 mm`, BS 1088 / ABNT NBR 9532)
- **10 mm** *(verify batch thickness `≥ 9.6 mm`!)*: **22 sheets** (hull skins, keel doubler, decks, cockpit benches, pilothouse)
- **12 mm**: **12 sheets** (Q1, Q2, Q6, Q7, F0–F7, cockpit sole, aft pilothouse bulkhead)
- **18 mm**: **12 sheets** *(~8–9 with concave CAM)* (Q3, Q4, Q5, Q8 transom `2×18=36 mm`, 3× laminated stem, 18 mm washboard)
- **6–9 mm**: **5 sheets** (bow berth, interior joinery, locker doors)
- **Total Real CNC (`M26-NESTING-2200x1600.dxf`):** **51 sheets** *(~46–47 with concave CAM optimization)*

## 2. Timber, Mat-Free Fiberglass, Epoxy, Steel, G10, Stainless, and Aluminum
- **Solid Timber (clear kiln-dried hardwood/C25):** inner keel `36×60` (2×18×60); 4× bottom stringers `28×52` (routed `0.36/0.77`); Chine 1 `36×36`; 4× topside stringers `30×60`; Chine 2 `34×34`; Sheer `35×45`; beams `30×55` + carlings `35×60`; dense hardwood keel base `4× 20×180×1420`; keel floors `6× 80×100` + `4× 40×40`; mast post `80×100`.
- **Composites:** **170 m² stitched ±45° Biaxial `EBX300`** (NO CSM mat) + **35 m² Plain Weave `RE190P`** + **110 kg marine epoxy** + **18 kg fillers** (`6 kg` silica, `8 kg` microballoons, `4 kg` milled fiber for Recipe 4) + **Peel-Ply** (`40 m²` wide + `15/25 cm` tape).
- **Keels & G10 Bed:** 2× 20 mm A36 blades `h=720 mm` (`135 kg/side`) + 2× `18→16.0±0.2 mm` machined flanges (`53 kg/side`) + **2× solid machined SAE 1020 steel billets `Ø180×1350 mm` (`217 kg/side`, ZERO lead! Total = `405 kg/keel` = `810 kg`)** + 2× **10 mm G10/FR4** plates (`1380×320`, `6×6 mm` groove) cast in place on Recipe 4 (`1.5→7.2 mm`) + `20× M16×100 DIN 7991 A4-80` (certified) + `20×` Ø32 G10 bushings + `10×` 316L `6×80×300` backing plates.
- **Rudders & Mast:** 2× 316L `Ø1¾" (44.45→32 mm) h7/h8 × 1780 mm` stocks + 4 POM bearings + M12 tie-bar; 1 unjointed seamless aluminum tube **`Ø5½"×3/16"` (`139.7×4.76 mm`, order `8.50 m` / cut `8.30 m`, certified `6061-T6`/`6005A-T6`)** + 316L step + UHMW plug + 2 split 316L collars + internal compression tubes + `50 mm²` lightning cable.
