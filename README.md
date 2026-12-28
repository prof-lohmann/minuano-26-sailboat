# Veleiro Minuano 26 — Projeto Naval Open-Source (Versão 3.0)

[![Idioma: Português](https://img.shields.io/badge/Idioma-Portugu%C3%AAs-0b1f3a?style=flat-square)](README.md)
[![Language: English](https://img.shields.io/badge/Language-English-1d6396?style=flat-square)](README_EN.md)
[![Licença Design: CC BY 4.0](https://img.shields.io/badge/Design%20%26%20Planos-CC%20BY%204.0-1f7a4d?style=flat-square)](LICENSE)
[![Licença Código: MIT](https://img.shields.io/badge/C%C3%B3digo%20%26%20Site-MIT-c8963e?style=flat-square)](LICENSE)
[![CE Category B](https://img.shields.io/badge/ISO%2012217--2-CE%20Cat.%20B%20(STIX%2023.8--34.8)-2b7db9?style=flat-square)](01_relatorio_engenharia/Minuano26_v3.0_Relatorio_Engenharia_PT.pdf)

![Veleiro Minuano 26 navegando](docs/images/hero_sailing.jpg)

> **Projeto Open-Source completo e bilíngue (PT-BR / EN)** de um veleiro monocasco *pilothouse* de **7,80 m** em compensado naval CNC, com quilhas duplas anti-enrosco para varar em pé na praia, pé-direito real de **1,95 m**, mastro tubo único de alumínio Ø5½" sem emendas, 13 pranchas executivas, DXFs CNC 1:1, CAD 3D, simulações OpenFOAM/XFOIL/Sailcut e manual passo a passo. **Livre para usar, construir, modificar e compartilhar** ([LICENSE](LICENSE)).

---

## Página de Divulgação Bilíngue (GitHub Pages)

Este repositório já inclui uma **página web completa em [`docs/`](docs/index.html)** com seletor instantâneo de idioma (**🇧🇷 PT / 🇺🇸 EN**), galeria de fotos e pranchas em tela cheia, especificações técnicas, orçamento e links automáticos de download.

### Como publicar no GitHub e ativar o site em 1 minuto
```bash
cd versao_3.0
git init -b main
git add .
git commit -m "Release Minuano 26 v3.0 — Open-Source Sailboat (PT/EN)"
git remote add origin https://github.com/<SEU_USUARIO>/minuano-26.git
git push -u origin main
```
No GitHub, acesse **Settings → Pages → Build and deployment → Source: `Deploy from a branch` → Branch: `main` / Folder: `/docs` → Save**.  
Em ~30 segundos o site estará no ar em `https://<SEU_USUARIO>.github.io/minuano-26/` (com todos os links de download resolvidos automaticamente para o seu repositório!).

---

## Especificações Principais (Versão 3.0)

| Parâmetro | Especificação |
| :--- | :--- |
| **LOA (casco / com gurupés)** | `7,80 m` / `8,55 m` |
| **LWL / Boca Máxima / BWL** | `7,54 m` / `2,80 m` / `2,22 m` |
| **Calado (casco / total)** | `0,421 m` / `1,02 m` |
| **Deslocamento (Leve / Cruzeiro / Máx.)** | `2.539 kg` / `2.969 kg` / `3.349 kg` |
| **Lastro (Quilhas Duplas Sem Haste)** | `920 kg` (`2× 460 kg`: chapa A36 20 mm + flange faceado 16 mm + `262 kg` Pb/bulbo) |
| **Assentamento das Quilhas** | Cama rígida **G10/FR4 10 mm moldada in-loco** (`1,5→7,2 mm` Receita 4) + sulco Sikaflex `6×6 mm` + `10× M16 A4-80` |
| **Casco & Estrutura** | 3 cones desenvolvíveis ($K \equiv 0$, `0,000 mm` warp), compensado 10 mm, **16 frames** (`Q1–Q8 + F0–F7`, vão máx. `950 mm`), longarinas contínuas |
| **Laminação** | Casco ext. 100% biaxial `EBX300` (sem manta); interior sem pano cheio (cantos + 3× epóxi); convés/cabine `1× RE190P` |
| **Lemes & Popa** | Lemes duplos externos NACA 0015 (`AISI 316L Ø50,00 h7/h8`, POM `0,40–0,60 mm`, tie-bar M12) em espelho `36 mm` |
| **Mastro & Velas** | Tubo único alumínio sem costura **`Ø5½" × 3/16"` (`6061-T6`/`6005A-T6`, `8,30 m`, `45,2 kg`)**, 5 cabos sem cruzetas, `34,44 m²` (Lead `9,91%`) |
| **Estabilidade ISO 12217-2 (Cat. B)** | `GM_T_ef = 0,921 m` · `AVS = 121,7°` (casco) / `180°` (PH) · **STIX = `23,8` (puro) / `28,8` (insub.) / `34,8` (PH)** |
| **Orçamento & Horas DIY** | `~775 h` · Ultra-DIY `R$ 103.990` · Enxuto Novo `R$ 133.240` · Completo `R$ 171.190` |

---

## Estrutura de Pastas

```text
versao_3.0/
├── README.md / README_EN.md                  (guias em Português e Inglês)
├── LICENSE                                   (CC BY 4.0 Design/Planos + MIT Código/Site)
├── docs/                                     (Site bilíngue PT/EN pronto para GitHub Pages)
├── 01_relatorio_engenharia/                  (Relatório de Engenharia PDF + LaTeX PT & EN)
├── 02_manual_construtor/                     (Manual do Construtor PDF + LaTeX PT & EN)
├── 03_construcao_cnc_e_pranchas/             (13 pranchas PDF/PNG, 2 DXF CNC 1:1, BOM, CAD 3D)
├── 04_orcamento_e_fornecedores/              (Orçamento 3 cenários PT/EN, CSV/JSON, guia alumínio)
└── 05_simulacoes_e_resultados/               (OpenFOAM, XFOIL, Sailcut, FreeCAD, Python + resultados)
```

---

## Licença Aberta e Segurança Naval

- **Planos, CAD, CNC, Manuais, Relatórios e Imagens:** [CC BY 4.0](LICENSE) (detectado automaticamente como `CC-BY-4.0` pelo GitHub — livre para usar, construir, modificar e compartilhar com atribuição).
- **Scripts de Engenharia (`*.py`, OpenFOAM, XFOIL) e Site (`docs/`):** [MIT License](LICENSE-CODE).
- **Segurança & Homologação:** ver [NOTICE.md](NOTICE.md) — fornecido "no estado em que se encontra" (*AS IS*); obtenha revisão formal e **ART de Engenheiro Naval (CREA / NORMAM-211/DPC)** e realize pesagem/prova de inclinação antes da navegação em mar aberto.
