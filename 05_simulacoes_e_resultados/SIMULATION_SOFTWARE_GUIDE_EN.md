# Simulation Software Files and Results Guide — Minuano 26 (Version 3.0)

This directory (`05_simulacoes_e_resultados/`) separates native engineering software inputs from archived results:
- **`arquivos_software_simulacao/`**: ready-to-open native project/input files for every engineering tool used;
- **`resultados/`**: auditable numerical outputs (`JSON`, `TXT`, solver convergence logs), final plots (`PNG`), and the independent audit report.

---

## How to Open and Re-Run Each Software Package

### 1. OpenFOAM (3D RANS $k$-$\omega$ SST Hydrodynamic CFD)
- **Folder:** `arquivos_software_simulacao/openfoam_casco_cfd/`
- **Contents:** full case tree (`0/`, `constant/`, `system/`), STL hull+appendages geometry (`minuano-26_casco_cfd.stl`), and automation scripts `rodar_cfd_casco.py` / `posproc_cfd.py`.
- **Run (OpenFOAM v1912+):**
  ```bash
  cd arquivos_software_simulacao/openfoam_casco_cfd
  blockMesh && surfaceFeatureExtract && snappyHexMesh -overwrite && simpleFoam
  ```
- **Post-processing:** open the case directly in **ParaView** (`paraFoam`) to inspect $C_p$ pressure distribution, streamlines, $y^+$, and boundary layer flow.
- **Archived results:** `resultados/resultados_cfd.json`, `resultados/cfd_pressao_velocidade.png`, and `log.*` files.

### 2. XFOIL 6.99 (2D Viscous Foil Polars for Keels and Rudders)
- **Folder:** `arquivos_software_simulacao/xfoil/`
- **Contents:** batch input files (`*.in`) for the 2% beveled flat plate, NACA 0010/0012/0015 keel sections ($Re = 3.01\times 10^6$), and NACA 0012/0015 rudder sections ($Re = 7.85\times 10^5$), plus `rodar_xfoil_sailcut.py`.
- **Run:**
  ```bash
  xfoil < leme_naca0015.in
  ```
- **Archived results:** `resultados/resultados_xfoil.json`, `resultados/xfoil_polares_comparacao.png`, and raw `*.txt` polars.

### 3. Sailcut CAD (3D Gaff Mainsail & Jib Lofting)
- **Folder:** `arquivos_software_simulacao/sailcut_cad/`
- **Contents:** `mestra_carangueja.saildef` (`21.54 m²`, 3 reefs) and `buja_gurupes.saildef` (`12.90 m²`).
- **Usage:** open directly in **Sailcut CAD** (`File -> Open`) to inspect 3D sail shape, export flat cloth panel DXF/SVG patterns for a sailmaker, or adjust draft and twist.

### 4. FreeCAD / STEP (Parametric 3D Solid Model)
- **Folder:** `arquivos_software_simulacao/freecad_cad/` (also mirrored in `03_construcao_cnc_e_pranchas/cad_3d/`)
- **Contents:** `minuano-26.FCStd` (native FreeCAD), `minuano-26_completo.step` (universal CAD/FEA exchange for Rhino, SolidWorks, Fusion 360, Ansys, Orca3D), and `gerar_cad_minuano26.py`.

### 5. Python Naval Architecture Engines (Free-Trim Hydrostatics, ISO 12217-2, VPP, ISO 12215)
- **Folder:** `arquivos_software_simulacao/python_motores_navais/`
- **Contents:** `parametros_casco.json`, `pesos_cg.json`, `motor_naval_minuano26.py`, and `escantilhoes_iso12215.py`.
- **Run (Python 3 + numpy/scipy/matplotlib):**
  ```bash
  cd arquivos_software_simulacao/python_motores_navais
  python3 escantilhoes_iso12215.py
  python3 motor_naval_minuano26.py
  ```
- **Archived results:** `resultados/resultados_minuano26.json`, `resultados/escantilhoes_iso12215.json`, `resultados/curva_gz.png`, `resultados/polar_vpp.png`, and `resultados/resistencia_e_motor.png`.
