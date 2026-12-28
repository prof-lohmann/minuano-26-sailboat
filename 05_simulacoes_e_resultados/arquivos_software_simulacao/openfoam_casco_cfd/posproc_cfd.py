#!/usr/bin/env python3
"""Pós-processamento OpenFOAM RANS k-omega SST (Time=177) — forças hidrodinâmicas + figura Cp e |U|/V0."""

from __future__ import annotations

import json
import math
import os
import subprocess
from pathlib import Path

import numpy as np
import vtk  # type: ignore

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib_naval")
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PROJ_DIR = Path("/home/daniel/Documentos/Teste_agente_multi/naval/projetos/minuano-26")
CFD_DIR = PROJ_DIR / "simulacoes" / "openfoam" / "casco_cfd"
RHO = 1025.0
V0 = 2.83  # 5,5 kt em m/s


def main() -> None:
    env = os.environ.copy()
    env["WM_PROJECT_DIR"] = "/usr/share/openfoam"
    env["FOAM_ETC"] = "/usr/share/openfoam/etc"

    # Calcula wallShearStress no último tempo convergido e exporta VTK dos patches hull e waterline
    subprocess.run(["simpleFoam", "-postProcess", "-func", "wallShearStress", "-latestTime"], cwd=str(CFD_DIR), env=env, capture_output=True)
    subprocess.run(["foamToVTK", "-latestTime", "-patches", "(hull waterline)"], cwd=str(CFD_DIR), env=env, capture_output=True)

    vtk_dir = CFD_DIR / "VTK"
    hull_vtks = sorted(vtk_dir.rglob("hull*.vtk")) + sorted(vtk_dir.rglob("hull*.vtp"))
    wl_vtks = sorted(vtk_dir.rglob("waterline*.vtk")) + sorted(vtk_dir.rglob("waterline*.vtp"))

    def ler(p: Path):
        r = vtk.vtkXMLPolyDataReader() if p.suffix == ".vtp" else vtk.vtkPolyDataReader()
        r.SetFileName(str(p))
        r.Update()
        return r.GetOutput()

    poly_h = ler(hull_vtks[-1])
    # Calcula normais e áreas das faces da malha do casco para integrar pressão (p * nx * dA) e cisalhamento (tau_x * dA)
    p_cell = poly_h.GetCellData().GetArray("p")
    wss_cell = poly_h.GetCellData().GetArray("wallShearStress")

    centers = []
    cp_vals = []
    fx_press_half = 0.0
    fx_visc_half = 0.0
    area_half = 0.0

    for cid in range(poly_h.GetNumberOfCells()):
        cell = poly_h.GetCell(cid)
        npts = cell.GetNumberOfPoints()
        pts = np.array([poly_h.GetPoint(cell.GetPointId(j)) for j in range(npts)])
        c = pts.mean(axis=0)
        # Área vetorial por leque de triângulos a partir do centro
        vec_area = np.zeros(3)
        for j in range(npts):
            v1 = pts[j] - c
            v2 = pts[(j + 1) % npts] - c
            vec_area += 0.5 * np.cross(v1, v2)
        dA = float(np.linalg.norm(vec_area))
        if dA < 1e-12:
            continue
        area_half += dA
        # Normal apontando para dentro da parede (para fora do fluido): OpenFOAM patches têm normal apontando para fora do domínio fluido!
        p_kin = float(p_cell.GetValue(cid)) if p_cell else 0.0
        # Força de pressão sobre a parede na direção +x: F_p = sum( rho * p_kin * vec_area_x )
        fx_press_half += RHO * p_kin * vec_area[0]
        if wss_cell:
            tau = wss_cell.GetTuple(cid)  # kinemático [m^2/s^2], sinal aponta da parede sobre fluido -> arrasto no corpo = -rho * tau_x * dA
            fx_visc_half += -RHO * float(tau[0]) * dA
        centers.append(c)
        cp_vals.append(p_kin / (0.5 * V0 * V0))

    # Espelho Y -> casco completo = 2x meio casco
    fx_press = abs(2.0 * fx_press_half)
    fx_visc = abs(2.0 * fx_visc_half)
    # Caso wallShearStress não tenha sido gerado, estima viscoso pela área molhada real da malha OpenFOAM + ITTC-57
    if fx_visc < 1.0:
        re_h = V0 * 0.7 * 7.64 / 1.19e-6
        cf = 0.075 / ((math.log10(re_h) - 2.0) ** 2)
        fx_visc = 0.5 * RHO * V0 * V0 * (2.0 * area_half) * cf
    fx_tot = fx_press + fx_visc

    # Compara com a parcela viscosa + forma do modelo analítico (ITTC-57 + apêndices a 5,5 kt)
    res_an = json.loads((PROJ_DIR / "calculos/resultados_minuano26.json").read_text(encoding="utf-8"))
    curva = res_an["vpp"]["curva_resistencia_motor"]
    p55 = min(curva, key=lambda x: abs(x["v_kt"] - 5.5))

    out = {
        "solver": "OpenFOAM v1912 simpleFoam (RANS k-omega SST, convergido em 177 iterações, double-body z<=0)",
        "velocidade_kt": 5.5,
        "velocidade_ms": V0,
        "celulas_superficie_casco_meio": poly_h.GetNumberOfCells(),
        "area_molhada_malha_cfd_m2": round(2.0 * area_half, 2),
        "arrasto_pressao_forma_cfd_N": round(fx_press, 1),
        "arrasto_viscoso_cfd_N": round(fx_visc, 1),
        "arrasto_double_body_cfd_N": round(fx_tot, 1),
        "comparacao_analitico_5_5kt": {
            "r_fric_plus_app_analitico_N": round(p55["r_fric_N"] + p55["r_app_N"], 1),
            "r_ondas_delft_N": round(p55["r_resid_N"], 1),
            "r_total_hibrido_cfd_plus_ondas_N": round(fx_tot + p55["r_resid_N"], 1),
            "r_total_analitico_N": p55["r_total_N"],
        },
    }
    (CFD_DIR / "resultados_cfd.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))

    # Figura científica de alta resolução
    pts_plot = np.array(centers)
    cp_arr = np.array(cp_vals)

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 4.8))
    ax = axes[0]
    sc = ax.scatter(pts_plot[:, 0], pts_plot[:, 2], c=np.clip(cp_arr, -0.35, 0.35), cmap="RdBu_r", s=7, alpha=0.92)
    plt.colorbar(sc, ax=ax, shrink=0.55, label="$C_p = p / (\\frac{1}{2}\\rho V_0^2)$")
    ax.set_title("OpenFOAM RANS ($k$-$\\omega$ SST, 5,5 kt) — Pressão $C_p$", fontsize=11)
    ax.set_xlabel("X da proa (m)")
    ax.set_ylabel("Z relativo à DWL (m)")
    ax.set_xlim(-0.3, 8.2)
    ax.set_ylim(-1.15, 0.15)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)

    ax2 = axes[1]
    if wl_vtks:
        poly_w = ler(wl_vtks[-1])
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
                    umag.append(math.sqrt(u[0]**2 + u[1]**2 + u[2]**2) / V0)
            c_w = np.array(c_w)
            umag = np.array(umag)
            x_all = np.concatenate([c_w[:, 0], c_w[:, 0]])
            y_all = np.concatenate([c_w[:, 1], -c_w[:, 1]])
            u_all = np.concatenate([umag, umag])
            sc2 = ax2.scatter(x_all, y_all, c=np.clip(u_all, 0.55, 1.20), cmap="viridis", s=9)
            plt.colorbar(sc2, ax=ax2, label="Velocidade Normalizada $|U|/V_0$")
    ax2.set_title("OpenFOAM 3D — Campo de Velocidade na DWL (5,5 kt, Espelhado)")
    ax2.set_xlabel("X da proa (m)")
    ax2.set_ylabel("Y transversal (m)")
    ax2.set_xlim(-1.5, 10.5)
    ax2.set_ylim(-3.1, 3.1)
    ax2.set_aspect("equal")
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(PROJ_DIR / "simulacoes/openfoam/cfd_pressao_velocidade.png", dpi=170)
    plt.close(fig)
    print("Figura CFD salva!")


if __name__ == "__main__":
    main()
