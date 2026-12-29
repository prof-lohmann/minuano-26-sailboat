# Minuano 26 Sailboat — Open-Source Naval Design Project (Version 3.0.2)

[![Idioma: Português](https://img.shields.io/badge/Idioma-Portugu%C3%AAs-0b1f3a?style=flat-square)](README.md)
[![Language: English](https://img.shields.io/badge/Language-English-1d6396?style=flat-square)](README_EN.md)
[![Design License: CC BY 4.0](https://img.shields.io/badge/Design%20%26%20Plans-CC%20BY%204.0-1f7a4d?style=flat-square)](LICENSE)
[![Code License: MIT](https://img.shields.io/badge/Code%20%26%20Website-MIT-c8963e?style=flat-square)](LICENSE)
[![CE Category B](https://img.shields.io/badge/ISO%2012217--2-CE%20Cat.%20B%20(STIX%2027.1--33.3)-2b7db9?style=flat-square)](01_relatorio_engenharia/Minuano26_v3.0_Engineering_Report_EN.pdf)

![Minuano 26 sailing offshore](docs/images/hero_sailing.jpg)

> **Complete bilingual Open-Source project (EN / PT-BR)** for a **7.80 m** CNC marine-plywood pilothouse monohull featuring slotless anti-snag twin bilge keels for upright beaching, true **1.95 m** standing headroom, a seamless Ø5½" aluminum mast, 17 executive shop drawings, 1:1 CNC DXF files, 3D CAD, OpenFOAM/XFOIL/Sailcut simulations, and step-by-step manuals. **Free to use, build, modify, and share** ([LICENSE](LICENSE)).


---

## Core Technical Specifications (Version 3.0.2)

| Parameter | Specification |
| :--- | :--- |
| **LOA (hull / with bowsprit)** | `7.80 m` / `8.55 m` |
| **LWL / Max Beam / BWL** | `7.54 m` / `2.80 m` / `2.21 m` |
| **Draft (hull / total)** | `0.411 m` / `1.11 m` |
| **Displacement (Light / Cruise / Max)** | `2,429 kg` / `2,859 kg` / `3,239 kg` |
| **Ballast (Slotless Twin Keels — 100% Steel, Zero Lead)** | `810 kg` (`28.3%` — `2× 405 kg`: 20 mm A36 blade `h=720 mm` `135 kg` + 16 mm machined flange `53 kg` + solid SAE 1020 turned steel billet `Ø180×1350 mm` `217 kg`) |
| **Keel Mounting Bed** | **Cast-in-place 10 mm G10/FR4 rigid bed** (`1.5→7.2 mm` Recipe 4) + `6×6 mm` perimeter Sikaflex groove + `10× M16 A4-80` |
| **Hull & Structure** | 3 developable cones ($K \equiv 0$, `0.000 mm` warp), 10 mm plywood, **16 frames** (`Q1–Q8 + F0–F7`, max. span `950 mm`), continuous stringers |
| **Lamination Schedule** | External hull 100% stitched biaxial `EBX300` (no CSM); interior corner tapes + 3× epoxy (no full cloth); deck/PH `1× RE190P` |
| **Rudders & Transom** | External twin NACA 0015 rudders (`AISI 316L Ø1¾" [44.45→32 mm] h7/h8` + Option B rounded skeg 0° / Ø5 mm Dyneema + Option C Pintle & Gudgeon, POM `0.40–0.60 mm`, M12 tie-bar) on solid `36 mm` transom |
| **Mast & Sail Plan** | Single-piece seamless aluminum tube **`Ø5½" × 3/16"` (`6061-T6`/`6005A-T6`, `8.30 m`, `45.2 kg`)**, spreaderless 5-stay rig, `34.44 m²` (Lead `9.34%`) |
| **ISO 12217-2 Stability (Cat. B)** | `GM_T_eff = 0.891 m` · `AVS = 116.9°` (bare) / `180°` (PH) · **STIX = `22.1` (bare) / `27.1` (unsink.) / `33.3` (PH)** |
| **DIY Budget & Build Hours** | `~775 h` · Ultra-DIY `BRL 101,590` · Lean New `BRL 130,640` · Complete `BRL 168,190` |

---

## Directory Structure

```text
versao_3.0/
├── README.md / README_EN.md                  (Portuguese & English master guides)
├── LICENSE                                   (CC BY 4.0 Design/Plans + MIT Code/Website)
├── docs/                                     (Bilingual PT/EN GitHub Pages showcase website)
├── 01_relatorio_engenharia/                  (Naval Engineering Report PDF + LaTeX PT & EN)
├── 02_manual_construtor/                     (Step-by-Step Builder's Manual PDF + LaTeX PT & EN)
├── 03_construcao_cnc_e_pranchas/             (17 PDF/PNG drawings, 2 1:1 CNC DXFs, BOM, 3D CAD)
├── 04_orcamento_e_fornecedores/              (3-scenario budget PT/EN, CSV/JSON, mast RFQ guide)
└── 05_simulacoes_e_resultados/               (OpenFOAM, XFOIL, Sailcut, FreeCAD, Python + results)
```

---

## Open License & Safety Notice

- **Plans, 3D CAD, CNC DXF, Manuals, Reports & Media:** [CC BY 4.0](LICENSE) (auto-detected as `CC-BY-4.0` by GitHub — free to use, build, modify, and share with attribution).
- **Engineering Scripts (`*.py`, OpenFOAM, XFOIL) & Website (`docs/`):** [MIT License](LICENSE-CODE).
- **Safety Disclaimer:** see [NOTICE.md](NOTICE.md) — provided "AS IS" without warranty. Obtain formal review from a licensed Naval Architect and complete actual weighing and inclining tests before offshore operation.
