# Veleiro Minuano 26 — Projeto Naval Open-Source (Versão 3.0.2)

[![Idioma: Português](https://img.shields.io/badge/Idioma-Portugu%C3%AAs-0b1f3a?style=flat-square)](README.md)
[![Language: English](https://img.shields.io/badge/Language-English-1d6396?style=flat-square)](README_EN.md)
[![Licença Design: CC BY 4.0](https://img.shields.io/badge/Design%20%26%20Planos-CC%20BY%204.0-1f7a4d?style=flat-square)](LICENSE)
[![Licença Código: MIT](https://img.shields.io/badge/C%C3%B3digo%20%26%20Site-MIT-c8963e?style=flat-square)](LICENSE)
[![CE Category B](https://img.shields.io/badge/ISO%2012217--2-CE%20Cat.%20B%20(STIX%2027.1--33.3)-2b7db9?style=flat-square)](01_relatorio_engenharia/Minuano26_v3.0_Relatorio_Engenharia_PT.pdf)

![Veleiro Minuano 26 navegando](docs/images/hero_sailing.jpg)

> **Projeto Open-Source completo e bilíngue (PT-BR / EN)** de um veleiro monocasco *pilothouse* de **7,80 m** em compensado naval CNC, com quilhas duplas anti-enrosco para varar em pé na praia, pé-direito real de **1,95 m**, mastro tubo único de alumínio Ø5½" sem emendas, 17 pranchas executivas, DXFs CNC 1:1, CAD 3D, simulações OpenFOAM/XFOIL/Sailcut e manual passo a passo. **Livre para usar, construir, modificar e compartilhar** ([LICENSE](LICENSE)).

---

## Especificações Principais (Versão 3.0.2)

| Parâmetro | Especificação |
| :--- | :--- |
| **LOA (casco / com gurupés)** | `7,80 m` / `8,55 m` |
| **LWL / Boca Máxima / BWL** | `7,54 m` / `2,80 m` / `2,21 m` |
| **Calado (casco / total)** | `0,411 m` / `1,11 m` |
| **Deslocamento (Leve / Cruzeiro / Máx.)** | `2.429 kg` / `2.859 kg` / `3.239 kg` |
| **Lastro (Quilhas Duplas 100% Aço — Zero Chumbo)** | `810 kg` (`28,3%` — `2× 405 kg`: chapa A36 20 mm `h=720 mm` `135 kg` + flange faceado 16 mm `53 kg` + tarugo maciço SAE 1020 `Ø180×1350 mm` torneado `217 kg`) |
| **Assentamento das Quilhas** | Cama rígida **G10/FR4 10 mm moldada in-loco** (`1,5→7,2 mm` Receita 4) + sulco Sikaflex `6×6 mm` + `10× M16 A4-80` |
| **Casco & Estrutura** | 3 cones desenvolvíveis ($K \equiv 0$, `0,000 mm` warp), compensado 10 mm, **16 frames** (`Q1–Q8 + F0–F7`, vão máx. `950 mm`), longarinas contínuas |
| **Laminação** | Casco ext. 100% biaxial `EBX300` (sem manta); interior sem pano cheio (cantos + 3× epóxi); convés/cabine `1× RE190P` |
| **Lemes & Popa** | Lemes duplos externos NACA 0015 (`AISI 316L Ø1¾" [44,45→32 mm] h7/h8` + Opção B skeg arredondado 0° / Dyneema Ø5 mm + Opção C *Pintle & Gudgeon*, POM `0,40–0,60 mm`, tie-bar M12) em espelho `36 mm` |
| **Mastro & Velas** | Tubo único alumínio sem costura **`Ø5½" × 3/16"` (`6061-T6`/`6005A-T6`, `8,30 m`, `45,2 kg`)**, 5 cabos sem cruzetas, `34,44 m²` (Lead `9,34%`) |
| **Estabilidade ISO 12217-2 (Cat. B)** | `GM_T_ef = 0,891 m` · `AVS = 116,9°` (casco) / `180°` (PH) · **STIX = `22,1` (puro) / `27,1` (insub.) / `33,3` (PH)** |
| **Orçamento & Horas DIY** | `~775 h` · Ultra-DIY `R$ 101.590` · Enxuto Novo `R$ 130.640` · Completo `R$ 168.190` |

---

## Estrutura de Pastas

```text
versao_3.0/
├── README.md / README_EN.md                  (guias em Português e Inglês)
├── LICENSE                                   (CC BY 4.0 Design/Planos + MIT Código/Site)
├── docs/                                     (Site bilíngue PT/EN pronto para GitHub Pages)
├── 01_relatorio_engenharia/                  (Relatório de Engenharia PDF + LaTeX PT & EN)
├── 02_manual_construtor/                     (Manual do Construtor PDF + LaTeX PT & EN)
├── 03_construcao_cnc_e_pranchas/             (17 pranchas PDF/PNG, 2 DXF CNC 1:1, BOM, CAD 3D)
├── 04_orcamento_e_fornecedores/              (Orçamento 3 cenários PT/EN, CSV/JSON, guia alumínio)
└── 05_simulacoes_e_resultados/               (OpenFOAM, XFOIL, Sailcut, FreeCAD, Python + resultados)
```

---

## Licença Aberta e Segurança Naval

- **Planos, CAD, CNC, Manuais, Relatórios e Imagens:** [CC BY 4.0](LICENSE) (detectado automaticamente como `CC-BY-4.0` pelo GitHub — livre para usar, construir, modificar e compartilhar com atribuição).
- **Scripts de Engenharia (`*.py`, OpenFOAM, XFOIL) e Site (`docs/`):** [MIT License](LICENSE-CODE).
- **Segurança & Homologação:** ver [NOTICE.md](NOTICE.md) — fornecido "no estado em que se encontra" (*AS IS*); obtenha revisão formal e **ART de Engenheiro Naval (CREA / NORMAM-211/DPC)** e realize pesagem/prova de inclinação antes da navegação em mar aberto.
