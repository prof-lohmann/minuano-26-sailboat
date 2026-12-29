# MINUANO 26 (Versão 3.0.2) — Especificações de Construção, 16 Frames e BOM Unificado

Conjunto completo de **17 pranchas executivas (PDF + PNG)**, **2 arquivos CNC 1:1 (DXF)**, tabela de cotas e modelos CAD 3D em `03_construcao_cnc_e_pranchas/`:

| Arquivo | Conteúdo Técnico |
| :--- | :--- |
| `M26-HL.pdf` / `.png` | Plano de Linhas completo (Perfil, *Half-Breadth* e *Body Plan*) da carena 3-cones ($K \equiv 0$) |
| `M26-frames1.pdf` / `.png` | Frames `F0, Q1, F1, Q2, F2, Q3, F3, Q4` cotados em mm + entalhes das longarinas |
| `M26-frames2.pdf` / `.png` | Frames `F4, Q5, F5, Q6, F6, Q7, F7, Q8 (36 mm)` cotados em mm |
| `M26-structure.pdf` / `.png` | Corte longitudinal (16 frames, vão máx. 950 mm), planta casco (longarinas desviadas) e convés |
| `M26-appendages.pdf` / `.png` | Quilhas duplas sem haste (chapa 20 mm h=720 mm soldada 86,3° + flange faceado 16 mm + cama G10 + tarugo maciço aço Ø180×1350 (217 kg, ZERO chumbo)) + lemes Ø1¾" |
| `M26-cadastes_e_fixacao_quilha.pdf` / `.png` | Cadastes externos zero-furo Q5/Q3 + grelha interna 8×10 + close-up cama rígida G10 + sulco Sikaflex 6×6 |
| `M26-quilha_corte_e_tarugo.pdf` / `.png` | Corte 6 vértices chapa 20 mm (cones proa/popa) + tornearia tarugo SAE 1020 `Ø180×1.350` (`200/900/250`, `218 kg`) + flange `16 mm` |
| `M26-leme_corte_4pranchas_15mm.pdf` / `.png` | Corte das 4 pranchas `15 mm` do leme, eixo `Ø1¾"→Ø32` 100% interno, espinha `3× 6×70×150` e cortes NACA 0015 puro |
| `M26-leme_opcoes_madeira_B_C.pdf` / `.png` | Alternativas opcionais 100% madeira/fibra: Opção B (skeg arredondado + dobradiça vertical `0°` + cadaste `45×100` + 4 costuras "X" Dyneema `Ø5 mm`) e Opção C (*Pintle & Gudgeon* `6 mm`) |
| `M26-leme_opcaoB_skeg_corte_tabuas.pdf` / `.png` | Corte das tábuas `15 mm` da Opção B (skeg + cadaste `45×100` + pá vertical nivelados em `z=-290`, colagem pós `3× EBX300` + `3× M8` Q8 e nesting real em 2 chapas `15 mm`) |
| `M26-leme_usinagem_solda_50mm.pdf` / `.png` | Tornearia/solda TIG 316L eixo `Ø1¾" (44,45→32 mm) h7/h8 × 1780`, buchas POM (`0,40–0,60 mm`), coaxialidade `≤ 0,05 mm` e tie-bar M12 |
| `M26-popa_motor_plataforma.pdf` / `.png` | Espelho Q8 (`36 mm`), mancais Ø64 H7 / eixo Ø1¾" (`668 kgf`), trilho motor 15 HP 25" XL (`-26,5 cm` DWL) e plataforma dobrável 2 níveis |
| `M26-mastro_aluminio_ferragens.pdf` / `.png` | Sapata 316L 8 mm, pino UHMW Ø128,7 + drenos, 2 colares 316L + *compression tubes*, caixa roldanas e raio `50 mm²` |
| `M26-sailplan.pdf` / `.png` | Plano vélico carangueja (`34,44 m²`) + mastro tubo único alumínio `Ø5½"×3/16"` (`6061-T6`/`6005A-T6`) + 5 cabos |
| `M26-LO_Color.pdf` / `.png` | Arranjo geral interno colorido cotado (pé-direito `1,95 m`, banheiro + cozinha BB, dinette + tanques/LiFePO4 EB) |
| `M26-panels_hull.pdf` / `.png` | 3 painéis desenvolvíveis do casco 10 mm ($K \equiv 0$) cotados a cada 500 mm + linhas *scarf* 1:8 |
| `M26-panels_deck_pilothouse.pdf` / `.png` | Convés, *pilothouse*, recortes das janelas 10 mm (laterais + frontais `620×450`), cockpit e bases das quilhas |
| `cnc_dxf/M26-LOFT.dxf` | Arquivo mestre CNC 1:1 (mm) — 26 camadas padronizadas, booleanos + *dogbones* `R=4,5 mm`, 631 entidades, **0 abertas** |
| `cnc_dxf/M26-NESTING-2200x1600.dxf` | Nesting CNC em chapas reais `2200×1600 mm` (**51 chapas**, peças `>2180 mm` segmentadas c/ scarf 1:8 / CL, **0 abertas**) |

## 1. Lista Unificada de Chapas de Compensado Naval (`2200 × 1600 mm`, ABNT NBR 9532 / BS 1088)
- **10 mm** *(verificar espessura real do lote `≥ 9,6 mm`!)*: **22 chapas** (casco, dobra quilha, convés, bancos cockpit, *pilothouse*)
- **12 mm**: **12 chapas** (Q1, Q2, Q6, Q7, F0–F7, piso cockpit, antepara ré *pilothouse*)
- **18 mm**: **12 chapas** *(~8–9 com CAM côncavo)* (Q3, Q4, Q5, espelho Q8 `2×18=36 mm`, 3× roda de proa, tábua tempestade 18 mm)
- **6–9 mm**: **5 chapas** (beliche, móveis internos e divisórias)
- **Total CNC real (`M26-NESTING-2200x1600.dxf`):** **51 chapas** *(~46–47 com otimização CAM côncava)*

## 2. Madeiras Maciças, Fibra Sem Manta, Epóxi, Aço, G10, Inox e Alumínio
- **Madeira maciça (Freijó/Cedro/Pinus C25):** quilha interna `36×60` (2×18×60); 4× longarinas fundo `28×52` (fracs `0,36/0,77`); Chine 1 `36×36`; 4× costado `30×60`; Chine 2 `34×34`; Borda `35×45`; vaus `30×55` + carlingas `35×60`; base quilhas `4× 20×180×1420` (madeira dura); grelha `6× 80×100` + `4× 40×40`; pilar mastro `80×100`.
- **Compósitos:** **170 m² Biaxial ±45° `EBX300`** (sem manta CSM) + **35 m² Tecido Plano `RE190P`** + **110 kg epóxi náutico** + **18 kg cargas** (`6 kg` sílica, `8 kg` microesfera, `4 kg` fibra moída p/ Receita 4) + **Peel-Ply** (`40 m²` + tape `15/25 cm`).
- **Quilhas & Cama G10:** 2× chapa A36 `20 mm` `h=720 mm` (`135 kg/lado`) + 2× flange `18→16,0±0,2 mm` faceado (`53 kg/lado`) + **2× tarugo maciço aço SAE 1020 `Ø180×1350 mm` torneado (`217 kg/lado`, ZERO chumbo! Total = `405 kg/quilha` = `810 kg`)** + 2× placa **G10/FR4 `10 mm`** (`1380×320`, sulco `6×6 mm`) moldada in-loco sobre Receita 4 (`1,5→7,2 mm`) + `20× M16×100 DIN 7991 A4-80` (com certificado) + `20×` buchas G10 Ø32 + `10×` contrachapas 316L `6×80×300`.
- **Lemes & Mastro:** 2× eixos 316L `Ø1¾" (44,45→32 mm) h7/h8 × 1780 mm` + 4 mancais POM + tie-bar M12; 1 barra única sem emendas alumínio **`Ø5½"×3/16"` (`139,7×4,76 mm`, `8,50 m` p/ corte `8,30 m`, `6061-T6`/`6005A-T6` certificada)** + sapata 316L + pino UHMW + 2 colares 316L + *compression tubes* + cabo raio `50 mm²`.
