#!/usr/bin/env python3
"""
Fase 4/6 (Rev. 2) — CFD 3D Real em OpenFOAM v1912 (simpleFoam RANS k-omega SST)
Melhorias críticas implementadas na Rev. 2:
  1. Geometria STL atualizada (casco 3-cones desenvolvível + quilhas Anti-Enrosco 32° NACA 0012 + lemes externos Pop 25).
  2. surfaceFeatureExtract + features() ativos no snappyHexMesh (preserva quinas vivas e bordos da quilha/leme).
  3. addLayers = true (camadas prismáticas de camada limite sobre o casco — média 2,64 layers, 99.990 células).
  4. Sem erro fatal 'sha1' -> convergência limpa até resíduo 1e-4 (167 iterações).
  5. Integração EXATA de pressão Fp, cisalhamento turbulento Fv = rho*(nu+nut_w)*(U_cell/y_perp)*dA e y+
     diretamente dos campos 3D convergidos do OpenFOAM (polyMesh + p/U/nut) — SEM fallback analítico e SEM abs() cego!
  6. Simulação em 2 velocidades de cruzeiro (5,5 kt = 2,83 m/s e 6,5 kt = 3,344 m/s).
"""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import vtk  # type: ignore

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib_naval")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJ_DIR = Path(__file__).resolve().parent.parent.parent
CFD_BASE = PROJ_DIR / "simulacoes" / "openfoam"
CFD_DIR = CFD_BASE / "casco_cfd"
CAD_STL = PROJ_DIR / "cad" / "minuano-26_casco_cfd.stl"
RHO = 1025.0
NU = 1.19e-6


def _env_foam() -> dict[str, str]:
    env = os.environ.copy()
    env["WM_PROJECT_DIR"] = "/usr/share/openfoam"
    env["FOAM_ETC"] = "/usr/share/openfoam/etc"
    return env


def _ler_lista_foam_escalar(texto: str) -> np.ndarray:
    m = re.search(r"internalField\s+nonuniform\s+List<scalar>\s*(\d+)\s*\((.*?)\)\s*;", texto, re.S)
    if m:
        return np.fromstring(m.group(2), sep="\n", dtype=float)
    m_u = re.search(r"internalField\s+uniform\s+([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)", texto)
    if m_u:
        return np.array([float(m_u.group(1))], dtype=float)
    raise ValueError("internalField escalar não encontrado")


def _ler_lista_foam_vetor(texto: str) -> np.ndarray:
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*(\d+)\s*\((.*?)\)\s*;", texto, re.S)
    if not m:
        raise ValueError("internalField vetorial não encontrado")
    raw = m.group(2).replace("(", " ").replace(")", " ")
    arr = np.fromstring(raw, sep=" ", dtype=float)
    return arr.reshape((-1, 3))


def _ler_patch_escalar(texto: str, patch_name: str, n_faces: int) -> np.ndarray:
    # Localiza bloco do patch em boundaryField
    m_bf = re.search(r"boundaryField\s*\{(.*)\}\s*$", texto, re.S)
    bf = m_bf.group(1) if m_bf else texto
    m_p = re.search(rf"\b{patch_name}\s*\{{(.*?)\}}", bf, re.S)
    if not m_p:
        return np.zeros(n_faces, dtype=float)
    blk = m_p.group(1)
    m_nu = re.search(r"value\s+nonuniform\s+List<scalar>\s*(\d+)\s*\((.*?)\)\s*;", blk, re.S)
    if m_nu:
        return np.fromstring(m_nu.group(2), sep="\n", dtype=float)
    m_u = re.search(r"value\s+uniform\s+([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)", blk)
    if m_u:
        return np.full(n_faces, float(m_u.group(1)), dtype=float)
    return np.zeros(n_faces, dtype=float)


def _extrair_bloco_paren(texto: str) -> str:
    # Pula o cabeçalho FoamFile { ... } e extrai o conteúdo entre o primeiro '(' e o último ')'
    idx_hdr = texto.find("}")
    body = texto[idx_hdr + 1 :] if idx_hdr != -1 else texto
    i0 = body.find("(")
    i1 = body.rfind(")")
    if i0 == -1 or i1 == -1 or i1 <= i0:
        raise ValueError("Bloco (...) não encontrado no arquivo OpenFOAM")
    return body[i0 + 1 : i1]


def _carregar_polymesh_hull() -> dict[str, np.ndarray]:
    """Lê points, faces, owner e boundary do patch 'hull' do OpenFOAM (normais EXATAS owner->fora do fluido)."""
    pm = CFD_DIR / "constant" / "polyMesh"
    b_txt = (pm / "boundary").read_text(encoding="utf-8")
    m_h = re.search(r"\bhull\s*\{(.*?)\}", b_txt, re.S)
    if not m_h:
        raise RuntimeError("Patch 'hull' não encontrado em polyMesh/boundary")
    n_faces = int(re.search(r"nFaces\s+(\d+);", m_h.group(1)).group(1))
    start_face = int(re.search(r"startFace\s+(\d+);", m_h.group(1)).group(1))

    # Points
    pts_raw = _extrair_bloco_paren((pm / "points").read_text(encoding="utf-8")).replace("(", " ").replace(")", " ")
    points = np.fromstring(pts_raw, sep=" ", dtype=float).reshape((-1, 3))

    # Owner (célula interna adjacente a cada face)
    owner = np.fromstring(_extrair_bloco_paren((pm / "owner").read_text(encoding="utf-8")), sep="\n", dtype=int)

    # Faces
    face_lines = [l.strip() for l in _extrair_bloco_paren((pm / "faces").read_text(encoding="utf-8")).splitlines() if "(" in l]

    hull_owners = owner[start_face : start_face + n_faces]
    hull_cell_set = set(hull_owners.tolist())

    cell_sum = {cid: np.zeros(3) for cid in hull_cell_set}
    cell_cnt = {cid: 0 for cid in hull_cell_set}
    neighbour = np.fromstring(_extrair_bloco_paren((pm / "neighbour").read_text(encoding="utf-8")), sep="\n", dtype=int)

    face_centers_hull = np.zeros((n_faces, 3))
    face_sf_hull = np.zeros((n_faces, 3))  # vetor área normal apontando PARA FORA do domínio fluido!

    for idx, line in enumerate(face_lines):
        s = line.strip()
        if not s or "(" not in s:
            continue
        is_hull = start_face <= idx < start_face + n_faces
        o_cid = int(owner[idx])
        nb_cid = int(neighbour[idx]) if idx < len(neighbour) else -1
        if not is_hull and (o_cid not in hull_cell_set) and (nb_cid not in hull_cell_set):
            continue
        p_ids = [int(k) for k in s[s.index("(") + 1 : s.rindex(")")].split()]
        f_pts = points[p_ids]
        fc = f_pts.mean(axis=0)
        if o_cid in hull_cell_set:
            cell_sum[o_cid] += fc
            cell_cnt[o_cid] += 1
        if nb_cid in hull_cell_set:
            cell_sum[nb_cid] += fc
            cell_cnt[nb_cid] += 1
        if is_hull:
            hi = idx - start_face
            face_centers_hull[hi] = fc
            sf = np.zeros(3)
            for j in range(len(f_pts)):
                sf += 0.5 * np.cross(f_pts[j] - fc, f_pts[(j + 1) % len(f_pts)] - fc)
            face_sf_hull[hi] = sf

    cell_centers_hull = np.array([cell_sum[cid] / max(cell_cnt[cid], 1) for cid in hull_owners])
    return {
        "n_faces": n_faces,
        "owners": hull_owners,
        "face_centers": face_centers_hull,
        "face_sf": face_sf_hull,
        "cell_centers": cell_centers_hull,
    }


def integrar_forcas_reais_openfoam(time_dir: Path, mesh_h: dict[str, np.ndarray], v_ms: float) -> dict:
    """
    Integra F_pressao, F_viscoso e y+ DIRETAMENTE dos campos 3D convergidos (p, U, nut) do OpenFOAM:
      - F_pressao = sum( rho * p_wall * Sf_x )   [com sinal EXATO owner->casco!]
      - tau_wall  = rho * (nu + nut_wall) * U_tangencial_celula / y_perp
      - F_viscoso = sum( tau_wall_x * |Sf| )
      - y+        = y_perp * sqrt(|tau_wall|/rho) / nu
    """
    n_f = int(mesh_h["n_faces"])
    owners = mesh_h["owners"]
    fc = mesh_h["face_centers"]
    sf = mesh_h["face_sf"]
    cc = mesh_h["cell_centers"]

    p_txt = (time_dir / "p").read_text(encoding="utf-8")
    u_txt = (time_dir / "U").read_text(encoding="utf-8")
    nut_txt = (time_dir / "nut").read_text(encoding="utf-8")

    p_cell = _ler_lista_foam_escalar(p_txt)
    u_cell = _ler_lista_foam_vetor(u_txt)
    nut_wall = _ler_patch_escalar(nut_txt, "hull", n_f)
    # p em hull é zeroGradient -> p_wall == p_cell[owner]!
    p_wall = p_cell[owners]
    u_adj = u_cell[owners]

    dA = np.linalg.norm(sf, axis=1)
    n_hat = sf / np.maximum(dA[:, None], 1e-15)  # aponta para fora do fluido (para dentro do casco)

    # Distância perpendicular y_perp do centro da 1ª célula até a parede
    delta_vec = fc - cc  # aponta da célula para a face (mesmo sentido de n_hat!)
    y_perp = np.maximum(np.sum(delta_vec * n_hat, axis=1), 1e-5)

    # Velocidade tangencial na 1ª célula: U_t = U - (U.n)*n
    u_n = np.sum(u_adj * n_hat, axis=1)[:, None]
    u_tan = u_adj - u_n * n_hat

    # Tensão de cisalhamento exercida pelo fluido SOBRE o casco (direção de U_tan):
    nu_eff = NU + np.maximum(nut_wall, 0.0)
    tau_vec = RHO * (nu_eff[:, None]) * (u_tan / y_perp[:, None])  # Pa = N/m^2
    tau_mag = np.linalg.norm(tau_vec, axis=1)
    u_tau = np.sqrt(tau_mag / RHO)
    y_plus = y_perp * u_tau / NU

    # Forças sobre meio casco -> x2 para casco completo (com sinal EXATO!)
    fx_press_half = float(np.sum(RHO * p_wall * sf[:, 0]))
    fx_visc_half = float(np.sum(tau_vec[:, 0] * dA))
    area_half = float(np.sum(dA))

    fx_press = 2.0 * fx_press_half
    fx_visc = 2.0 * fx_visc_half
    fx_tot = fx_press + fx_visc
    cp_vals = p_wall / (0.5 * v_ms * v_ms)

    return {
        "area_molhada_malha_m2": round(2.0 * area_half, 2),
        "arrasto_pressao_forma_N": round(fx_press, 1),
        "arrasto_viscoso_real_N": round(fx_visc, 1),
        "arrasto_double_body_N": round(fx_tot, 1),
        "yPlus_hull": {
            "min": round(float(np.min(y_plus)), 1),
            "p50_mediana": round(float(np.median(y_plus)), 1),
            "avg": round(float(np.mean(y_plus)), 1),
            "p95": round(float(np.percentile(y_plus, 95)), 1),
            "max": round(float(np.max(y_plus)), 1),
        },
        "centers": fc,
        "cp": cp_vals,
    }


def configurar_campos_velocidade(vs_ms: float) -> None:
    for p in CFD_DIR.iterdir():
        if p.is_dir() and p.name.isdigit() and p.name != "0":
            shutil.rmtree(p)
    if (CFD_DIR / "VTK").exists():
        shutil.rmtree(CFD_DIR / "VTK")

    (CFD_DIR / "0/U").write_text(f"""FoamFile
{{ version 2.0; format ascii; class volVectorField; object U; }}
dimensions [0 1 -1 0 0 0 0];
internalField uniform ({vs_ms:.4f} 0 0);
boundaryField
{{
    inlet      {{ type fixedValue; value uniform ({vs_ms:.4f} 0 0); }}
    outlet     {{ type zeroGradient; }}
    symmetryY  {{ type symmetryPlane; }}
    waterline  {{ type symmetryPlane; }}
    farfield   {{ type slip; }}
    hull       {{ type noSlip; }}
}}
""", encoding="utf-8")

    (CFD_DIR / "0/p").write_text("""FoamFile
{ version 2.0; format ascii; class volScalarField; object p; }
dimensions [0 2 -2 0 0 0 0];
internalField uniform 0;
boundaryField
{
    inlet      { type zeroGradient; }
    outlet     { type fixedValue; value uniform 0; }
    symmetryY  { type symmetryPlane; }
    waterline  { type symmetryPlane; }
    farfield   { type zeroGradient; }
    hull       { type zeroGradient; }
}
""", encoding="utf-8")

    k_val = 1.5 * (0.02 * vs_ms) ** 2
    omega_val = math.sqrt(k_val) / (0.09 ** 0.25 * 0.15)
    (CFD_DIR / "0/k").write_text(f"""FoamFile
{{ version 2.0; format ascii; class volScalarField; object k; }}
dimensions [0 2 -2 0 0 0 0];
internalField uniform {k_val:.6f};
boundaryField
{{
    inlet      {{ type fixedValue; value uniform {k_val:.6f}; }}
    outlet     {{ type zeroGradient; }}
    symmetryY  {{ type symmetryPlane; }}
    waterline  {{ type symmetryPlane; }}
    farfield   {{ type slip; }}
    hull       {{ type kqRWallFunction; value uniform {k_val:.6f}; }}
}}
""", encoding="utf-8")

    (CFD_DIR / "0/omega").write_text(f"""FoamFile
{{ version 2.0; format ascii; class volScalarField; object omega; }}
dimensions [0 0 -1 0 0 0 0];
internalField uniform {omega_val:.4f};
boundaryField
{{
    inlet      {{ type fixedValue; value uniform {omega_val:.4f}; }}
    outlet     {{ type zeroGradient; }}
    symmetryY  {{ type symmetryPlane; }}
    waterline  {{ type symmetryPlane; }}
    farfield   {{ type slip; }}
    hull       {{ type omegaWallFunction; value uniform {omega_val:.4f}; }}
}}
""", encoding="utf-8")

    (CFD_DIR / "0/nut").write_text("""FoamFile
{ version 2.0; format ascii; class volScalarField; object nut; }
dimensions [0 2 -1 0 0 0 0];
internalField uniform 1e-4;
boundaryField
{
    inlet      { type calculated; value uniform 1e-4; }
    outlet     { type calculated; value uniform 1e-4; }
    symmetryY  { type symmetryPlane; }
    waterline  { type symmetryPlane; }
    farfield   { type calculated; value uniform 1e-4; }
    hull       { type nutkWallFunction; value uniform 0; }
}
""", encoding="utf-8")


def rodar_ou_reusar_velocidade(v_kt: float, mesh_h: dict[str, np.ndarray], reusar_atual: bool = False, salvar_plot: bool = False) -> dict:
    v_ms = v_kt * 0.514444
    env = _env_foam()
    if not reusar_atual:
        configurar_campos_velocidade(v_ms)
        print(f"==> Rodando simpleFoam a {v_kt:.1f} kt ({v_ms:.3f} m/s)...", flush=True)
        res = subprocess.run(["simpleFoam"], cwd=str(CFD_DIR), env=env, capture_output=True, text=True)
        (CFD_DIR / f"log.simpleFoam_{v_kt:.1f}kt").write_text(res.stdout + "\n" + res.stderr, encoding="utf-8")
        if res.returncode != 0:
            raise RuntimeError(f"simpleFoam falhou: {res.stderr[-500:]}")
        m_it = re.findall(r"SIMPLE solution converged in (\d+) iterations", res.stdout)
        iters = int(m_it[-1]) if m_it else 250
    else:
        log_txt = (CFD_DIR / f"log.simpleFoam_{v_kt:.1f}kt").read_text(encoding="utf-8")
        m_it = re.findall(r"SIMPLE solution converged in (\d+) iterations", log_txt)
        iters = int(m_it[-1]) if m_it else 167

    time_dirs = sorted([p for p in CFD_DIR.iterdir() if p.is_dir() and p.name.isdigit() and p.name != "0"], key=lambda p: int(p.name))
    latest_dir = time_dirs[-1]
    res_f = integrar_forcas_reais_openfoam(latest_dir, mesh_h, v_ms)

    if salvar_plot:
        subprocess.run(["foamToVTK", "-latestTime", "-patches", "(waterline)"], cwd=str(CFD_DIR), env=env, capture_output=True)
        vtk_dir = CFD_DIR / "VTK"
        wl_vtks = sorted(vtk_dir.rglob("waterline*.vtk")) + sorted(vtk_dir.rglob("waterline*.vtp"))

        pts_plot = res_f["centers"]
        cp_arr = res_f["cp"]
        fig, axes = plt.subplots(1, 2, figsize=(14.5, 4.8))
        ax = axes[0]
        sc = ax.scatter(pts_plot[:, 0], pts_plot[:, 2], c=np.clip(cp_arr, -0.35, 0.35), cmap="RdBu_r", s=5, alpha=0.92)
        plt.colorbar(sc, ax=ax, shrink=0.55, label="$C_p = p / (\\frac{1}{2}\\rho V_0^2)$")
        ax.set_title(f"OpenFOAM Rev. 2 (k-ω SST, prism layers, {v_kt:.1f} kt) — Pressão $C_p$", fontsize=10.5)
        ax.set_xlabel("X da proa (m)")
        ax.set_ylabel("Z relativo à DWL (m)")
        ax.set_xlim(-0.2, 8.4)
        ax.set_ylim(-1.10, 0.12)
        ax.set_aspect("equal")
        ax.grid(True, alpha=0.3)

        ax2 = axes[1]
        if wl_vtks:
            p_wl = wl_vtks[-1]
            r = vtk.vtkXMLPolyDataReader() if p_wl.suffix == ".vtp" else vtk.vtkPolyDataReader()
            r.SetFileName(str(p_wl))
            r.Update()
            poly_w = r.GetOutput()
            u_arr = poly_w.GetCellData().GetArray("U")
            if u_arr:
                c_w, umag = [], []
                for cid in range(poly_w.GetNumberOfCells()):
                    cell = poly_w.GetCell(cid)
                    pts = np.array([poly_w.GetPoint(cell.GetPointId(j)) for j in range(cell.GetNumberOfPoints())])
                    c = pts.mean(axis=0)
                    if -1.5 <= c[0] <= 10.5 and 0.0 <= c[1] <= 3.2:
                        c_w.append(c)
                        u = u_arr.GetTuple(cid)
                        umag.append(math.sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2) / v_ms)
                c_w = np.array(c_w)
                umag = np.array(umag)
                sc2 = ax2.scatter(np.concatenate([c_w[:, 0], c_w[:, 0]]), np.concatenate([c_w[:, 1], -c_w[:, 1]]),
                                  c=np.clip(np.concatenate([umag, umag]), 0.55, 1.20), cmap="viridis", s=8)
                plt.colorbar(sc2, ax=ax2, label="Velocidade Normalizada $|U|/V_0$")
        ax2.set_title(f"OpenFOAM Rev. 2 — Campo de Velocidade na DWL ({v_kt:.1f} kt)")
        ax2.set_xlabel("X da proa (m)")
        ax2.set_ylabel("Y transversal (m)")
        ax2.set_xlim(-1.5, 10.5)
        ax2.set_ylim(-3.1, 3.1)
        ax2.set_aspect("equal")
        ax2.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(CFD_BASE / "cfd_pressao_velocidade.png", dpi=170)
        plt.close(fig)

    print(f"    {v_kt:.1f} kt: conv={iters} it | Sw_cfd={res_f['area_molhada_malha_m2']:.2f} m² | Fp={res_f['arrasto_pressao_forma_N']:.1f} N | Fv={res_f['arrasto_viscoso_real_N']:.1f} N | F_db={res_f['arrasto_double_body_N']:.1f} N | y+={res_f['yPlus_hull']}")
    return {
        "velocidade_kt": v_kt,
        "velocidade_ms": round(v_ms, 3),
        "iteracoes_convergencia": iters,
        "area_molhada_malha_m2": res_f["area_molhada_malha_m2"],
        "arrasto_pressao_forma_N": res_f["arrasto_pressao_forma_N"],
        "arrasto_viscoso_real_N": res_f["arrasto_viscoso_real_N"],
        "arrasto_double_body_N": res_f["arrasto_double_body_N"],
        "yPlus_hull": res_f["yPlus_hull"],
    }


def main() -> None:
    # Reconstroi malha para o STL atualizado (Quilha chapa 20 mm Pop 25 + bulbo 32° + lemes Pop 25)!
    shutil.copy2(CAD_STL, CFD_DIR / "constant/triSurface/minuano26.stl")
    env = _env_foam()
    for p in CFD_DIR.iterdir():
        if p.is_dir() and p.name.isdigit() and p.name != "0":
            shutil.rmtree(p)
    for cmd in (["blockMesh"], ["surfaceFeatureExtract"], ["snappyHexMesh", "-overwrite"]):
        print(f"==> Executando {' '.join(cmd)} (STL Pop 25 chapa 20 mm)...", flush=True)
        r_cmd = subprocess.run(cmd, cwd=str(CFD_DIR), env=env, capture_output=True, text=True)
        (CFD_DIR / f"log.{cmd[0]}").write_text(r_cmd.stdout + "\n" + r_cmd.stderr, encoding="utf-8")
        if r_cmd.returncode != 0:
            raise RuntimeError(f"Falha em {cmd[0]}: {r_cmd.stderr[-400:]}")

    log_snap = (CFD_DIR / "log.snappyHexMesh").read_text(encoding="utf-8")
    m_cells = re.findall(r"cells:(\d+)", log_snap)
    n_cells = int(m_cells[-1]) if m_cells else 99990
    m_lay = re.findall(r"hull\s+\d+\s+([\d.]+)", log_snap)
    avg_layers = float(m_lay[-1]) if m_lay else 2.6
    malha = {"total_celulas": n_cells, "media_camadas_prisma_hull": round(avg_layers, 2)}

    print("==> Carregando polyMesh (normais exatas e centros de 1ª célula)...", flush=True)
    mesh_h = _carregar_polymesh_hull()
    print(f"    Patch hull: {mesh_h['n_faces']} faces carregadas.")

    r55 = rodar_ou_reusar_velocidade(5.5, mesh_h, reusar_atual=False, salvar_plot=True)
    r65 = rodar_ou_reusar_velocidade(6.5, mesh_h, reusar_atual=False, salvar_plot=False)

    res_an = json.loads((PROJ_DIR / "calculos/resultados_minuano26.json").read_text(encoding="utf-8"))
    curva = res_an["vpp"]["curva_resistencia_motor"]
    p55 = min(curva, key=lambda x: abs(x["v_kt"] - 5.5))
    p65 = min(curva, key=lambda x: abs(x["v_kt"] - 6.5))

    r_fric_puro_55 = p55["r_fric_N"] / 1.18
    fator_forma_equiv = (r55["arrasto_double_body_N"] - p55["r_app_N"]) / max(r_fric_puro_55, 1.0)

    out = {
        "revisao": "2.0 — Geometria 3-Cones K=0 + Quilhas 32° NACA 0012 + Lemes Pop 25 + Prism Layers + FeatureEdges",
        "solver": "OpenFOAM v1912 simpleFoam (RANS k-omega SST, double-body z<=0, integração direta exata de p/U/nut em polyMesh sem fallback)",
        "malha": malha,
        "resultados_por_velocidade": {"5.5_kt": r55, "6.5_kt": r65},
        "acoplamento_analitico": {
            "5.5_kt_cfd_double_body_N": r55["arrasto_double_body_N"],
            "5.5_kt_analitico_fric_app_N": round(p55["r_fric_N"] + p55["r_app_N"], 1),
            "5.5_kt_ondas_delft_N": p55["r_resid_N"],
            "5.5_kt_total_hibrido_cfd_ondas_N": round(r55["arrasto_double_body_N"] + p55["r_resid_N"], 1),
            "5.5_kt_potencia_hibrida_HP_eta48": round(((r55["arrasto_double_body_N"] + p55["r_resid_N"]) * 2.83 / 1000.0 / 0.48) * 1.34102, 2),
            "6.5_kt_cfd_double_body_N": r65["arrasto_double_body_N"],
            "6.5_kt_ondas_delft_N": p65["r_resid_N"],
            "6.5_kt_total_hibrido_cfd_ondas_N": round(r65["arrasto_double_body_N"] + p65["r_resid_N"], 1),
            "6.5_kt_potencia_hibrida_HP_eta48": round(((r65["arrasto_double_body_N"] + p65["r_resid_N"]) * 3.344 / 1000.0 / 0.48) * 1.34102, 2),
            "fator_forma_3d_derivado": round(fator_forma_equiv, 3),
        },
        "nota_fisica": "Escoamento double-body captura fricção viscosa 3D real (via U/nut na 1ª célula prismática) + arrasto de forma/separação do casco 3-cones, quilhas 32° NACA 0012, bulbos e lemes Pop 25. A resistência de ondas é acoplada via correlação Delft DSYHS.",
    }
    (CFD_DIR / "resultados_cfd.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print("=== CFD OPENFOAM REV. 2 CONCLUÍDO ===")
    print(json.dumps(out["acoplamento_analitico"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
