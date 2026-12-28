# Guia dos Arquivos de Simulação e Resultados — Minuano 26 (Versão 3.0)

Esta pasta (`05_simulacoes_e_resultados/`) está organizada em dois diretórios independentes:
- **`arquivos_software_simulacao/`**: arquivos nativos prontos para abrir, editar e re-executar nos respectivos softwares de engenharia;
- **`resultados/`**: saídas numéricas auditáveis (`JSON`, `TXT`, logs de convergência), gráficos finais (`PNG`) e o relatório da auditoria independente.

---

## Como Abrir e Re-Executar Cada Software

### 1. OpenFOAM (CFD Hidrodinâmico 3D RANS $k$-$\omega$ SST)
- **Pasta:** `arquivos_software_simulacao/openfoam_casco_cfd/`
- **Conteúdo:** caso completo (`0/`, `constant/`, `system/`), geometria de entrada (`minuano-26_casco_cfd.stl`) e scripts `rodar_cfd_casco.py` / `posproc_cfd.py`.
- **Execução (OpenFOAM v1912+):**
  ```bash
  cd arquivos_software_simulacao/openfoam_casco_cfd
  blockMesh && surfaceFeatureExtract && snappyHexMesh -overwrite && simpleFoam
  ```
- **Visualização:** abra o diretório do caso diretamente no **ParaView** (`paraFoam`) para inspecionar pressão $C_p$, linhas de corrente, $y^+$ e camada limite.
- **Resultados salvos:** `resultados/resultados_cfd.json`, `resultados/cfd_pressao_velocidade.png` e logs `log.*`.

### 2. XFOIL 6.99 (Análise Viscosa 2D de Perfis de Quilha e Leme)
- **Pasta:** `arquivos_software_simulacao/xfoil/`
- **Conteúdo:** arquivos de comando (`*.in`) para chapa plana 2%, NACA 0010/0012/0015 de quilha ($Re = 3{,}01\times 10^6$) e NACA 0012/0015 de leme ($Re = 7{,}85\times 10^5$), além do script `rodar_xfoil_sailcut.py`.
- **Execução:**
  ```bash
  xfoil < leme_naca0015.in
  ```
- **Resultados salvos:** `resultados/resultados_xfoil.json`, `resultados/xfoil_polares_comparacao.png` e arquivos de polar `*.txt`.

### 3. Sailcut CAD (Modelagem e Corte das Velas Carangueja e Buja)
- **Pasta:** `arquivos_software_simulacao/sailcut_cad/`
- **Conteúdo:** `mestra_carangueja.saildef` (`21,54 m²`, 3 rizos) e `buja_gurupes.saildef` (`12,90 m²`).
- **Uso:** abra diretamente no **Sailcut CAD** (`File -> Open`) para visualizar a geometria 3D das velas, exportar moldes de corte dos panos (*panels*) em DXF/SVG para a veleria ou ajustar profundidade (*camber*) e torção (*twist*).

### 4. FreeCAD / STEP (Modelo Sólido Paramétrico 3D)
- **Pasta:** `arquivos_software_simulacao/freecad_cad/` (espelhado em `03_construcao_cnc_e_pranchas/cad_3d/`)
- **Conteúdo:** `minuano-26.FCStd` (nativo FreeCAD), `minuano-26_completo.step` (intercâmbio universal CAD/FEA: SolidWorks, Rhino, Fusion 360, Ansys, Orca3D) e `gerar_cad_minuano26.py`.

### 5. Motores Navais em Python (Hidrostática Trim Livre, ISO 12217-2, VPP e ISO 12215)
- **Pasta:** `arquivos_software_simulacao/python_motores_navais/`
- **Conteúdo:** `parametros_casco.json`, `pesos_cg.json`, `motor_naval_minuano26.py` e `escantilhoes_iso12215.py`.
- **Execução (Python 3 + numpy/scipy/matplotlib):**
  ```bash
  cd arquivos_software_simulacao/python_motores_navais
  python3 escantilhoes_iso12215.py
  python3 motor_naval_minuano26.py
  ```
- **Resultados salvos:** `resultados/resultados_minuano26.json`, `resultados/escantilhoes_iso12215.json`, `resultados/curva_gz.png`, `resultados/polar_vpp.png` e `resultados/resistencia_e_motor.png`.
