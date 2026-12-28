#!/usr/bin/env python3
"""
Fase 4 (Rev. 2) — Simulação Viscosa 2D Real no XFOIL 6.99 + Projeto de Velas Sailcut (.saildef)
atualizado para:
  - Quilhas Anti-Enrosco 32° carenadas em perfil REAL NACA 0012 (comparadas à chapa plana ~2% t/c!)
  - Lemes Duplos Externos Pop 25 NACA 0015 (c_raiz=400 mm, eixo Ø50 mm)
  - Mastro Oco de Madeira Tiki 30 deck-stepped (8,30 m em x=2,81 m, brandais 6° + burros volantes)
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
import re
import subprocess
from pathlib import Path

import numpy as np

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib_naval")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJ_DIR = Path(__file__).resolve().parent.parent
XFOIL_DIR = PROJ_DIR / "simulacoes" / "xfoil"
SAILCUT_DIR = PROJ_DIR / "simulacoes" / "sailcut"
XFOIL_DIR.mkdir(parents=True, exist_ok=True)
SAILCUT_DIR.mkdir(parents=True, exist_ok=True)


def rodar_ponto_xfoil(args: tuple[str, float, float]) -> tuple[float, float, float, float] | None:
    naca, re_val, alpha = args
    inp = f"PLOP\nG\n\nNACA {naca}\nPANE\nOPER\nVISC {re_val:.3e}\nITER 220\nALFA {alpha:.2f}\nQUIT\n"
    try:
        res = subprocess.run(["xfoil"], input=inp, text=True, capture_output=True, timeout=12)
        out = res.stdout + "\n" + res.stderr
    except Exception:
        return None
    if "VISCAL:  Convergence failed" in out:
        return None
    m_cl = re.findall(r"a\s*=\s*([-\d.]+)\s+CL\s*=\s*([-\d.]+)", out)
    m_cd = re.findall(r"Cm\s*=\s*([-\d.]+)\s+CD\s*=\s*([-\d.]+)", out)
    if not m_cl or not m_cd:
        return None
    a_val, cl_val = float(m_cl[-1][0]), float(m_cl[-1][1])
    cm_val, cd_val = float(m_cd[-1][0]), float(m_cd[-1][1])
    if cd_val <= 0.0 or cd_val > 0.5:
        return None
    return (a_val, cl_val, cd_val, cm_val)


def rodar_xfoil_caso(naca: str, re_val: float, nome_caso: str, alphas_alvo: list[float]) -> dict:
    tarefas = [(naca, re_val, a) for a in alphas_alvo]
    with ThreadPoolExecutor(max_workers=6) as ex:
        pts = [p for p in ex.map(rodar_ponto_xfoil, tarefas) if p is not None]
    pts.sort(key=lambda t: t[0])

    lines = [
        f"# XFOIL 6.99 Viscous Polar (Rev. 2) — NACA {naca} | Re = {re_val:.3e}",
        f"# {'alpha':>7s} {'CL':>9s} {'CD':>10s} {'CM':>9s} {'L/D':>8s}",
    ]
    for a, cl, cd, cm in pts:
        lines.append(f"  {a:7.2f} {cl:9.4f} {cd:10.5f} {cm:9.4f} {cl/max(cd,1e-5):8.2f}")
    (XFOIL_DIR / f"{nome_caso}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    if not pts:
        return {"naca": naca, "Re": re_val, "convergiu": False}

    a_arr = np.array([p[0] for p in pts])
    cl_arr = np.array([p[1] for p in pts])
    cd_arr = np.array([p[2] for p in pts])
    idx_max = int(np.argmax(cl_arr))
    ld = cl_arr / np.maximum(cd_arr, 1e-5)
    idx_ld = int(np.argmax(ld))
    return {
        "naca": naca, "Re": round(re_val, 0), "convergiu": True, "n_pontos": len(pts),
        "cd0": round(float(cd_arr[0]), 5), "cl_max": round(float(cl_arr[idx_max]), 3),
        "alpha_stall_deg": round(float(a_arr[idx_max]), 1), "ld_max": round(float(ld[idx_ld]), 1),
        "alpha_ld_max_deg": round(float(a_arr[idx_ld]), 1),
        "alphas": a_arr.tolist(), "cls": cl_arr.tolist(), "cds": cd_arr.tolist(),
    }


def gerar_sailcut_xml_e_figura(cfg: dict) -> None:
    v = cfg["velas"]
    p_mm = int(v["P_testa_mastro_m"] * 1000)
    e_mm = int(v["E_retranca_m"] * 1000)
    g_mm = int(v["G_carangueja_m"] * 1000)
    gaff_deg_sc = round(90.0 - float(v["angulo_carangueja_deg"]), 1)
    # Altura da retranca acima do convés deck-stepped (z_boom 2,38 - z_conves 1,45 = 0,93 m = 930 mm)
    tack_y_mm = 930

    mestra_xml = f"""<?xml version="1.0"?>
<!DOCTYPE SailcutData>
<SailcutData>
 <CSailDef name="saildef">
  <int name="sailType" value="0"/>
  <int name="sailCut" value="1"/>
  <real name="LOA" value="7800"/>
  <real name="foreI" value="{int(v['I_proa_m']*1000)}"/>
  <real name="foreJ" value="{int(v['J_proa_m']*1000)}"/>
  <real name="tackX" value="{int(v['x_mastro_m']*1000)}"/>
  <real name="tackY" value="{tack_y_mm}"/>
  <real name="luffL" value="{p_mm}"/>
  <real name="rake" value="140"/>
  <real name="gaffDeg" value="{gaff_deg_sc}"/>
  <real name="gaffL" value="{g_mm}"/>
  <real name="footL" value="{e_mm}"/>
  <real name="luffR" value="45"/>
  <real name="gaffR" value="60"/>
  <real name="leechR" value="110"/>
  <real name="footR" value="95"/>
  <real name="luffRP" value="50"/>
  <real name="gaffRP" value="50"/>
  <real name="leechRP" value="50"/>
  <real name="footRP" value="50"/>
  <real name="clothW" value="910"/>
  <real name="seamW" value="15"/>
  <real name="leechHemW" value="35"/>
  <real name="footHemW" value="35"/>
  <real name="hemsW" value="25"/>
  <real name="twistDeg" value="14"/>
  <real name="sheetDeg" value="6"/>
  <string name="sailID" value="Minuano26_Rev2_Mestra_Carangueja_Tiki30"/>
 </CSailDef>
</SailcutData>
"""
    (SAILCUT_DIR / "mestra_carangueja.saildef").write_text(mestra_xml, encoding="utf-8")

    i_mm = int(v["I_proa_m"] * 1000)
    j_mm = int(v["J_proa_m"] * 1000)
    luff_buja = int(math.hypot(i_mm, j_mm) * 0.96)
    foot_buja = int(j_mm * 1.02)
    buja_xml = f"""<?xml version="1.0"?>
<!DOCTYPE SailcutData>
<SailcutData>
 <CSailDef name="saildef">
  <int name="sailType" value="1"/>
  <int name="sailCut" value="1"/>
  <real name="LOA" value="7800"/>
  <real name="foreI" value="{i_mm}"/>
  <real name="foreJ" value="{j_mm}"/>
  <real name="tackX" value="-700"/>
  <real name="tackY" value="280"/>
  <real name="luffL" value="{luff_buja}"/>
  <real name="rake" value="{j_mm}"/>
  <real name="gaffDeg" value="45"/>
  <real name="gaffL" value="120"/>
  <real name="footL" value="{foot_buja}"/>
  <real name="luffR" value="-35"/>
  <real name="gaffR" value="0"/>
  <real name="leechR" value="-60"/>
  <real name="footR" value="75"/>
  <real name="clothW" value="910"/>
  <real name="seamW" value="15"/>
  <real name="leechHemW" value="30"/>
  <real name="footHemW" value="30"/>
  <real name="hemsW" value="25"/>
  <real name="twistDeg" value="10"/>
  <real name="sheetDeg" value="8"/>
  <string name="sailID" value="Minuano26_Rev2_Buja_Gurupes"/>
 </CSailDef>
</SailcutData>
"""
    (SAILCUT_DIR / "buja_gurupes.saildef").write_text(buja_xml, encoding="utf-8")

    res = json.loads((PROJ_DIR / "calculos" / "resultados_minuano26.json").read_text(encoding="utf-8"))
    bal = res["balanco_e_cargas"]
    A = np.array(bal["vertices_mestra"]["A"])
    B = np.array(bal["vertices_mestra"]["B"])
    C = np.array(bal["vertices_mestra"]["C"])
    D = np.array(bal["vertices_mestra"]["D"])
    J1 = np.array(bal["vertices_buja"]["J1"])
    J2 = np.array(bal["vertices_buja"]["J2"])
    J3 = np.array(bal["vertices_buja"]["J3"])

    fig, ax = plt.subplots(figsize=(10.2, 7.6))
    ax.fill([0.0, 7.8, 7.8, 7.5, 0.22, 0.0], [1.66, 1.42, 0.41, 0.36, 0.34, 1.66], color="#cbd5e0", edgecolor="#2d3748", lw=1.6)
    ax.fill([1.05, 1.45, 2.90, 3.35, 5.35, 5.35, 1.05], [1.56, 1.74, 1.72, 2.22, 2.22, 1.44, 1.56], color="#edf2f7", edgecolor="#4a5568", lw=1.5)
    xm = A[0]
    xcad = float(v["x_cadastes_m"])
    ax.plot([-0.75, 0.65], [1.72, 1.66], color="#744210", lw=3.5, label="Gurupés fixo (0,75 m)")
    ax.plot([xm, xm], [1.45, float(v["altura_mastro_total_z_m"])], color="#8b4513", lw=4.5, label="Mastro Oco Madeira Tiki 30 (8,30 m deck-stepped)")
    ax.plot([xm, xm], [0.05, 1.45], color="#4a5568", lw=3.0, ls="--", label="Pilar compressão sobre anel A3 (x=2,81 m)")
    ax.plot([A[0], B[0]], [A[1], B[1]], color="#744210", lw=3.0)
    ax.plot([D[0], C[0]], [D[1], C[1]], color="#744210", lw=3.0)

    m_poly = np.vstack([A, B, C, D, A])
    ax.fill(m_poly[:, 0], m_poly[:, 1], color="#fefcbf", edgecolor="#b7791f", lw=2.0, alpha=0.86,
            label=f"Mestra Carangueja ({bal['area_mestra_carangueja_m2']} m²)")
    for k, frac in enumerate([0.18, 0.36, 0.54], start=1):
        p_luff = A + frac * (D - A)
        p_leech = B + frac * 0.72 * (C - B)
        ax.plot([p_luff[0], p_leech[0]], [p_luff[1], p_leech[1]], color="#975a16", ls="--", lw=1.2)
        ax.text(p_leech[0] - 0.68, p_leech[1] + 0.08, f"Rizo {k}", fontsize=8.2, color="#744210")

    j_poly = np.vstack([J1, J2, J3, J1])
    ax.fill(j_poly[:, 0], j_poly[:, 1], color="#bee3f8", edgecolor="#2b6cb0", lw=2.0, alpha=0.78,
            label=f"Buja c/ enrolador ({bal['area_buja_m2']} m²)")

    # Estai de proa, bobstay, brandais principais (6° em x=2,95 m -> abertura >75° da carangueja!) e burros volantes!
    ax.plot([J1[0], J3[0]], [J1[1], J3[1]], "k-", lw=1.2)
    ax.plot([J1[0], 0.12], [J1[1], 0.55], "k--", lw=1.1, label="Bobstay inox")
    ax.plot([xm, xcad], [float(v["altura_mastro_total_z_m"]) - 0.35, 1.44], "k-", lw=1.2, label="Brandais Ø6 (6° em x=2,95 m -> livre!)")
    ax.plot([xm, 6.20], [float(v["altura_mastro_total_z_m"]) - 0.45, 1.38], "r:", lw=1.3, label="Burros volantes Dyneema Ø6 (running backstays)")

    ax.scatter([bal["x_ce_m"]], [bal["z_ce_m"]], color="#dd6b20", s=95, zorder=8, label=f"CE (x={bal['x_ce_m']:.2f} m, z={bal['z_ce_m']:.2f} m)")
    ax.scatter([bal["x_clr_m"]], [bal["z_clr_m"]], color="#6b46c1", marker="X", s=95, zorder=8, label=f"CLR (Lead={bal['lead_pct_lwl']:.1f}% LWL)")
    ax.axhline(res["hidrostatica_cruzeiro"]["z_linha_agua_m"], color="#0077be", ls="-.", lw=1.4)

    ax.set_title("Minuano 26 Rev. 2 — Plano Vélico Carangueja + Mastro Oco Tiki 30 + Burros Volantes")
    ax.set_xlabel("X da proa (m)")
    ax.set_ylabel("Z da linha de base (m)")
    ax.set_aspect("equal")
    ax.set_xlim(-1.6, 8.6)
    ax.set_ylim(-0.9, 10.6)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=7.6, loc="upper left", frameon=True)
    plt.tight_layout()
    plt.savefig(SAILCUT_DIR / "plano_velico_carangueja.png", dpi=170)
    plt.close(fig)


def main() -> None:
    cfg = json.loads((PROJ_DIR / "calculos" / "parametros_casco.json").read_text(encoding="utf-8"))
    c_q = 0.5 * (float(cfg["quilha"]["corda_raiz_m"]) + float(cfg["quilha"]["corda_ponta_m"]))
    c_r = 0.5 * (float(cfg["leme"]["corda_raiz_m"]) + float(cfg["leme"]["corda_ponta_m"]))
    re_quilha = 2.83 * c_q / 1.19e-6  # ~3.01e6
    re_leme = 2.83 * c_r / 1.19e-6    # ~7.85e5
    alphas = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 14.0, 15.0, 16.0, 17.0, 18.0]

    casos = [
        ("0002", re_quilha, "quilha_chapa_plana_2pct_ref"),
        ("0010", re_quilha, "quilha_naca0010"),
        ("0012", re_quilha, "quilha_naca0012"),
        ("0015", re_quilha, "quilha_naca0015"),
        ("0012", re_leme, "leme_naca0012"),
        ("0015", re_leme, "leme_naca0015"),
    ]
    resultados = {}
    for naca, re_v, nome in casos:
        resultados[nome] = rodar_xfoil_caso(naca, re_v, nome, alphas)
        r = resultados[nome]
        if r.get("convergiu"):
            print(f"[XFOIL Rev.2] {nome:28s} | Re={re_v:.2e} | pts={r['n_pontos']:2d} | Cd0={r['cd0']:.5f} | CLmax={r['cl_max']:.3f} @ {r['alpha_stall_deg']}° | (L/D)max={r['ld_max']:.1f}")
        else:
            print(f"[XFOIL Rev.2] {nome:28s} | FALHOU")

    (XFOIL_DIR / "resultados_xfoil.json").write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2))
    cores = {
        "quilha_chapa_plana_2pct_ref": "#718096",
        "quilha_naca0010": "#3182ce", "quilha_naca0012": "#1a365d", "quilha_naca0015": "#2f855a",
        "leme_naca0012": "#c53030", "leme_naca0015": "#dd6b20",
    }
    estilos = {
        "quilha_chapa_plana_2pct_ref": ":",
        "quilha_naca0010": "--", "quilha_naca0012": "-", "quilha_naca0015": "-.",
        "leme_naca0012": "--", "leme_naca0015": "-",
    }
    labels = {
        "quilha_chapa_plana_2pct_ref": "Ref. Chapa Plana 2% (s/ carenagem — estol cedo!)",
        "quilha_naca0010": "Quilha Carenada NACA 0010",
        "quilha_naca0012": "Quilha Carenada NACA 0012 (ADOTADA)",
        "quilha_naca0015": "Quilha Carenada NACA 0015",
        "leme_naca0012": "Leme Pop 25 NACA 0012",
        "leme_naca0015": "Leme Pop 25 NACA 0015 (ADOTADO)",
    }
    for k, r in resultados.items():
        if r.get("convergiu"):
            ax1.plot(r["alphas"], r["cls"], marker="o", ms=3, color=cores[k], ls=estilos[k], lw=2.0,
                     label=f"{labels[k]} (CLmax={r['cl_max']:.2f} @ {r['alpha_stall_deg']:.0f}°)")
            ax2.plot(r["cds"], r["cls"], marker="o", ms=3, color=cores[k], ls=estilos[k], lw=2.0,
                     label=f"{labels[k]} (Cd0={r['cd0']:.4f})")

    ax1.set_title("XFOIL 6.99 (Rev. 2) — Sustentação CL(α) | Prova da Carenagem NACA 0012")
    ax1.set_xlabel("Ângulo de Ataque α (graus)")
    ax1.set_ylabel("Coeficiente de Sustentação CL")
    ax1.grid(True, alpha=0.35)
    ax1.legend(fontsize=7.6)

    ax2.set_title("XFOIL 6.99 (Rev. 2) — Polar de Arrasto CL vs CD")
    ax2.set_xlabel("Coeficiente de Arrasto CD")
    ax2.set_ylabel("Coeficiente de Sustentação CL")
    ax2.set_xlim(0, 0.05)
    ax2.grid(True, alpha=0.35)
    ax2.legend(fontsize=7.6)
    plt.tight_layout()
    plt.savefig(XFOIL_DIR / "xfoil_polares_comparacao.png", dpi=170)
    plt.close(fig)

    gerar_sailcut_xml_e_figura(cfg)
    print(f"[Sailcut Rev.2] .saildef e plano vélico Tiki 30 atualizados em {SAILCUT_DIR}")


if __name__ == "__main__":
    main()
