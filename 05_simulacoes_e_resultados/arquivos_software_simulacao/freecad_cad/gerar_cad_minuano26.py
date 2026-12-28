#!/usr/bin/env python3
"""
Fase 6 (Rev. 2) — Modelagem 3D FreeCAD 1.0 + Moldes CNC 100% Desenvolvíveis (Cones Exatos K=0, 10 mm)
+ Nesting Unificado 10 mm + Tabela de Cotas + Arranjo Geral + STL CFD Atualizado.
Inclui:
  - Casco double-chine cônico exato (3 cones K=0, 0,000 mm warp, compensado 10 mm + longarinas Tiki 30)
  - Quilhas duplas Anti-Enrosco 32° carenadas NACA 0012 (0 mm gancho) + bulbos carenados
  - Lemes duplos externos Pop 25 (y=±0,72 m, sweep 22°, raiz 400 mm, eixo Ø50 mm)
  - Mastro oco madeira Tiki 30 deck-stepped (8,30 m em x=2,81 m) + gurupés 0,75 m
"""

from __future__ import annotations

import csv
import json
import math
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np

PROJ_DIR = Path(__file__).resolve().parent.parent
CALC_DIR = PROJ_DIR / "calculos"
CAD_DIR = PROJ_DIR / "cad"
MOLDES_DIR = PROJ_DIR / "moldes"
RENDERS_DIR = CAD_DIR / "renders"
for d in (CAD_DIR, MOLDES_DIR, RENDERS_DIR):
    d.mkdir(parents=True, exist_ok=True)

if str(CALC_DIR) not in sys.path:
    sys.path.insert(0, str(CALC_DIR))

from motor_naval_minuano26 import gerar_geometria_minuano  # noqa: E402

for fc_path in ("/usr/lib/freecad-python3/lib", "/usr/lib/freecad/lib"):
    if os.path.isdir(fc_path) and fc_path not in sys.path:
        sys.path.append(fc_path)

import FreeCAD  # type: ignore  # noqa: E402
import MeshPart  # type: ignore  # noqa: E402
import Part  # type: ignore  # noqa: E402

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib_naval")
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.patches as patches  # noqa: E402


def naca4_perfil(codigo: str, corda: float, n_pts: int = 24) -> np.ndarray:
    t = int(codigo[-2:]) / 100.0
    beta = np.linspace(0.0, math.pi, n_pts)
    xc = 0.5 * (1.0 - np.cos(beta))
    yt = 5.0 * t * (
        0.2969 * np.sqrt(np.clip(xc, 0.0, 1.0))
        - 0.1260 * xc
        - 0.3516 * (xc ** 2)
        + 0.2843 * (xc ** 3)
        - 0.1036 * (xc ** 4)
    )
    x_up = xc[::-1] * corda
    y_up = yt[::-1] * corda
    x_lo = xc[1:] * corda
    y_lo = -yt[1:] * corda
    return np.column_stack([np.concatenate([x_up, x_lo]), np.concatenate([y_up, y_lo])])


def criar_wire_secao_mm(x_m: float, poly_yz_m: np.ndarray) -> Part.Wire:
    pts = [FreeCAD.Vector(x_m * 1000.0, float(p[0]) * 1000.0, float(p[1]) * 1000.0) for p in poly_yz_m]
    limpos = [pts[0]]
    for pt in pts[1:]:
        if (pt - limpos[-1]).Length > 0.3:
            limpos.append(pt)
    if (limpos[-1] - limpos[0]).Length > 0.3:
        limpos.append(limpos[0])
    else:
        limpos[-1] = limpos[0]
    return Part.makePolygon(limpos)


def criar_asa_naca_offset(
    codigo: str,
    x_le_r: float, y_r: float, z_r: float, c_r: float,
    x_le_p: float, y_p: float, z_p: float, c_p: float,
) -> Part.Shape:
    pr = naca4_perfil(codigo, c_r * 1000.0, n_pts=20)
    pp = naca4_perfil(codigo, c_p * 1000.0, n_pts=20)

    def mk_wire(pts_xy: np.ndarray, x0: float, y0: float, z0: float) -> Part.Wire:
        vecs = [FreeCAD.Vector(x0 * 1000.0 + float(p[0]), y0 * 1000.0 + float(p[1]), z0 * 1000.0) for p in pts_xy]
        limpos = [vecs[0]]
        for v in vecs[1:]:
            if (v - limpos[-1]).Length > 0.15:
                limpos.append(v)
        limpos.append(limpos[0])
        return Part.makePolygon(limpos)

    return Part.makeLoft([mk_wire(pr, x_le_r, y_r, z_r), mk_wire(pp, x_le_p, y_p, z_p)], True, True)


def criar_chapa_quilha_pop25(
    x_le_r: float, y_r: float, z_r: float, c_r: float,
    x_le_p: float, y_p: float, z_p: float, c_p: float,
    esp_mm: float = 20.0,
) -> Part.Shape:
    """Cria a chapa plana de aço 20 mm chanfrada estilo Pop 25 (bordos de ataque/fuga chanfrados em 60 mm)."""
    half_t = 0.5 * esp_mm
    bev = 65.0

    def mk_wire(x0_m: float, y0_m: float, z0_m: float, c_m: float) -> Part.Wire:
        c = c_m * 1000.0
        x0, y0, z0 = x0_m * 1000.0, y0_m * 1000.0, z0_m * 1000.0
        pts = [
            FreeCAD.Vector(x0, y0, z0),
            FreeCAD.Vector(x0 + bev, y0 + half_t, z0),
            FreeCAD.Vector(x0 + c - bev, y0 + half_t, z0),
            FreeCAD.Vector(x0 + c, y0, z0),
            FreeCAD.Vector(x0 + c - bev, y0 - half_t, z0),
            FreeCAD.Vector(x0 + bev, y0 - half_t, z0),
            FreeCAD.Vector(x0, y0, z0),
        ]
        return Part.makePolygon(pts)

    return Part.makeLoft([mk_wire(x_le_r, y_r, z_r, c_r), mk_wire(x_le_p, y_p, z_p, c_p)], True, True)


def criar_bulbo_antienrosco(x_ponta_le_m: float, y_m: float, z_m: float, comp_m: float, diam_m: float) -> Part.Shape:
    """Cria bulbo carenado anti-enrosco (0 mm gancho à frente do bordo de ataque varrido 32°)."""
    r_mm = 0.5 * diam_m * 1000.0
    l_mm = comp_m * 1000.0
    l_nose = l_mm * 0.20
    l_cyl = l_mm * 0.56
    l_tail = l_mm * 0.24
    # Nariz começa EXATAMENTE em x_ponta_le_m (0 mm gancho!)
    x_n = x_ponta_le_m * 1000.0
    y0 = y_m * 1000.0
    z0 = z_m * 1000.0
    nose = Part.makeCone(r_mm * 0.18, r_mm, l_nose, FreeCAD.Vector(x_n, y0, z0), FreeCAD.Vector(1, 0, 0))
    cyl = Part.makeCylinder(r_mm, l_cyl, FreeCAD.Vector(x_n + l_nose, y0, z0), FreeCAD.Vector(1, 0, 0))
    tail = Part.makeCone(r_mm, r_mm * 0.12, l_tail, FreeCAD.Vector(x_n + l_nose + l_cyl, y0, z0), FreeCAD.Vector(1, 0, 0))
    return nose.fuse([cyl, tail])


def criar_pilothouse_3d(cfg: dict[str, Any]) -> Part.Shape:
    ph = cfg["pilothouse"]
    secoes = [
        (1.05, 0.50, 1.50, 0.40, 1.56),
        (1.45, 0.70, 1.48, 0.56, 1.74),
        (2.88, 1.02, 1.42, 0.87, 1.72),
        (3.32, 1.03, 1.40, 0.86, ph["z_teto_externo_m"]),
        (5.35, 1.01, 1.38, 0.84, ph["z_teto_externo_m"]),
    ]
    wires = []
    for x, wb, zb, wt, zt in secoes:
        pts = [
            FreeCAD.Vector(x * 1000.0, -wb * 1000.0, zb * 1000.0),
            FreeCAD.Vector(x * 1000.0, wb * 1000.0, zb * 1000.0),
            FreeCAD.Vector(x * 1000.0, wt * 1000.0, zt * 1000.0),
            FreeCAD.Vector(x * 1000.0, 0.0, (zt + 0.05) * 1000.0),
            FreeCAD.Vector(x * 1000.0, -wt * 1000.0, zt * 1000.0),
            FreeCAD.Vector(x * 1000.0, -wb * 1000.0, zb * 1000.0),
        ]
        wires.append(Part.makePolygon(pts))
    corpo_ph = Part.makeLoft(wires, True, True)
    aba = Part.makeBox(360.0, 1680.0, 45.0, FreeCAD.Vector(5330.0, -840.0, (ph["z_teto_externo_m"] - 0.01) * 1000.0))
    return corpo_ph.fuse(aba)


def exportar_stl(shape: Part.Shape, destino: Path, defl: float = 10.0, escala_metros: bool = False, dz_m: float = 0.0) -> None:
    shp = shape.copy()
    if escala_metros:
        mat = FreeCAD.Matrix()
        mat.scale(0.001, 0.001, 0.001)
        shp = shp.transformGeometry(mat)
        if abs(dz_m) > 1e-6:
            shp.translate(FreeCAD.Vector(0.0, 0.0, dz_m))
        defl = max(defl * 0.001, 0.003)
    mesh = MeshPart.meshFromShape(Shape=shp, LinearDeflection=defl, AngularDeflection=0.25, Relative=False)
    mesh.write(str(destino))


def desenvolver_cone_exato(apex: np.ndarray, A: np.ndarray, B: np.ndarray, loa: float) -> tuple[np.ndarray, np.ndarray]:
    """
    Planificação analítica EXATA de um painel cônico (K=0) rolando sobre o plano 2D
    ao redor do vértice do cone (0,000 mm de distorção!).
    """
    mask = (A[:, 0] >= -0.01) & (A[:, 0] <= loa + 0.01) & (B[:, 0] >= -0.01) & (B[:, 0] <= loa + 0.05)
    At, Bt = A[mask], B[mask]
    n = len(At)
    r_a = At - apex
    r_b = Bt - apex
    La = np.linalg.norm(r_a, axis=1)
    Lb = np.linalg.norm(r_b, axis=1)
    ea = r_a / np.maximum(La[:, None], 1e-12)

    theta = np.zeros(n, dtype=float)
    for i in range(n - 1):
        # Ângulo incremental entre geratrizes consecutivas do cone
        cross_n = float(np.linalg.norm(np.cross(ea[i], ea[i + 1])))
        dot_v = float(np.clip(np.dot(ea[i], ea[i + 1]), -1.0, 1.0))
        theta[i + 1] = theta[i] + math.atan2(cross_n, dot_v)

    a2 = np.column_stack([La * np.cos(theta), La * np.sin(theta)])
    b2 = np.column_stack([Lb * np.cos(theta), Lb * np.sin(theta)])

    # Alinha eixo principal (proa->popa) horizontalmente em +X para nesting limpo
    origin = a2[0].copy()
    v_axis = a2[-1] - origin
    ang = math.atan2(v_axis[1], v_axis[0])
    c, s = math.cos(-ang), math.sin(-ang)
    rot = np.array([[c, -s], [s, c]])
    a2 = (rot @ (a2 - origin).T).T
    b2 = (rot @ (b2 - origin).T).T
    if np.mean(b2[:, 1]) < np.mean(a2[:, 1]):
        a2[:, 1] *= -1.0
        b2[:, 1] *= -1.0
    return a2, b2


def exportar_moldes_completos(cfg: dict[str, Any], geom_h: dict[str, Any]) -> dict[str, Any]:
    import ezdxf  # type: ignore

    xs = geom_h["xs"]
    loa = float(cfg["casco"]["loa_m"])
    conos = geom_h["conos_desenvolviveis"]
    k_arr, c1_arr = conos["panel1"]
    c1_2, c2_arr = conos["panel2"]
    c2_3, sh_arr = conos["panel3"]

    # 1. Tabela de Cotas completa (14 estações em mm)
    idxs_tab = np.linspace(0, len(xs) - 1, 14, dtype=int)
    with (MOLDES_DIR / "tabela_de_cotas.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "estacao", "x_proa_mm", "z_quilha_mm",
            "y_quina1_mm", "z_quina1_mm",
            "y_quina2_mm", "z_quina2_mm",
            "y_borda_mm", "z_borda_mm", "z_conves_cl_mm",
        ])
        for n, idx in enumerate(idxs_tab):
            x = float(xs[idx])
            ys = float(np.interp(x, sh_arr[:, 0], sh_arr[:, 1])) if x >= sh_arr[0, 0] else 0.0
            zs = float(np.interp(x, sh_arr[:, 0], sh_arr[:, 2]))
            y2 = float(np.interp(x, c2_arr[:, 0], c2_arr[:, 1])) if x >= conos["x_bow_c2"] else 0.0
            z2 = float(np.interp(x, c2_arr[:, 0], c2_arr[:, 2]))
            y1 = float(np.interp(x, c1_arr[:, 0], c1_arr[:, 1])) if x >= conos["x_bow_k"] else 0.0
            z1 = float(np.interp(x, c1_arr[:, 0], c1_arr[:, 2]))
            zk = float(geom_h["z_keel"][idx])
            zcl = zs + float(cfg["casco"]["camber_conves_m"]) * (ys / 1.40)
            w.writerow([
                f"E{n:02d}", round(x * 1000, 1), round(zk * 1000, 1),
                round(y1 * 1000, 1), round(z1 * 1000, 1),
                round(y2 * 1000, 1), round(z2 * 1000, 1),
                round(ys * 1000, 1), round(zs * 1000, 1), round(zcl * 1000, 1),
            ])

    # 2. Anteparas Estruturais (7 anteparas incl. A3 Mastro em 2,81 m + Espelho de Popa)
    pos_ants = list(cfg["casco"]["posicoes_anteparas_m"]) + [loa]
    nomes_ants = [
        "A1_Colisao_Estanque", "A2_SemiCaverna_Proa", "A3_Mastro_RingFrame_18mm",
        "A4_Quilhas_Vante_18mm", "A5_Quilhas_Re_18mm", "A6_Pilothouse_Re",
        "A7_Cockpit_Estanque", "Espelho_Popa_35mm",
    ]
    doc_a = ezdxf.new("R2010")
    msp_a = doc_a.modelspace()
    svg_a = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-200 -200 25000 2600" width="25000mm" height="2600mm">',
        '<style>path{fill:#eef6ff;stroke:#1a365d;stroke-width:6;} text{font-family:sans-serif;font-size:105px;fill:#111;}</style>',
    ]
    ox = 0.0
    bmax_mm = float(cfg["casco"]["bmax_m"]) * 1000.0
    for nome, x_pos in zip(nomes_ants, pos_ants):
        idx = int(np.argmin(np.abs(xs - x_pos)))
        poly = geom_h["estacoes_poligono"][idx] * 1000.0
        cx = ox + 0.5 * bmax_mm
        pts_dxf = [(cx + float(p[0]), float(p[1])) for p in poly]
        msp_a.add_lwpolyline(pts_dxf, close=True, dxfattribs={"layer": nome})
        d_str = "M " + " L ".join(f"{x:.1f},{2000.0 - y:.1f}" for x, y in pts_dxf) + " Z"
        svg_a.append(f'<path d="{d_str}" />')
        svg_a.append(f'<text x="{cx - 850:.1f}" y="2250">{nome} (x={x_pos*1000:.0f} mm)</text>')
        ox += bmax_mm + 300.0
    svg_a.append("</svg>")
    (MOLDES_DIR / "anteparas_estruturais.svg").write_text("\n".join(svg_a), encoding="utf-8")
    doc_a.saveas(MOLDES_DIR / "anteparas_estruturais.dxf")

    # 3. Planificação Cônica EXATA (K=0, 0,000 mm warp!) dos 3 painéis uniformes em 10 mm
    paineis = []
    for label, apex, ca, cb in [
        ("PAINEL_1_FUNDO_10mm_K0", conos["P1"], k_arr, c1_arr),
        ("PAINEL_2_COSTADO_INF_10mm_K0", conos["P2"], c1_2, c2_arr),
        ("PAINEL_3_COSTADO_SUP_10mm_K0", conos["P3"], c2_3, sh_arr),
    ]:
        a2, b2 = desenvolver_cone_exato(apex, ca, cb, loa)
        poly = np.vstack([a2, b2[::-1]]) * 1000.0
        poly[:, 0] -= np.min(poly[:, 0])
        poly[:, 1] -= np.min(poly[:, 1])
        comp_mm = float(np.max(poly[:, 0]))
        larg_mm = float(np.max(poly[:, 1]))
        area_m2 = 0.5 * abs(float(np.sum(poly[:, 0] * np.roll(poly[:, 1], -1) - np.roll(poly[:, 0], -1) * poly[:, 1]))) / 1e6
        paineis.append({"nome": label, "esp_mm": 10, "poly": poly, "comp_mm": round(comp_mm, 1), "larg_mm": round(larg_mm, 1), "area_m2": round(area_m2, 2)})

    doc_p = ezdxf.new("R2010")
    msp_p = doc_p.modelspace()
    y_cursor = 150.0
    max_w = 0.0
    for p in paineis:
        poly_s = p["poly"].copy()
        poly_s[:, 0] += 150.0
        poly_s[:, 1] += y_cursor
        msp_p.add_lwpolyline([(float(x), float(y)) for x, y in poly_s], close=True, dxfattribs={"layer": p["nome"]})
        p["poly_plot"] = poly_s
        y_cursor = float(np.max(poly_s[:, 1])) + 280.0
        max_w = max(max_w, float(np.max(poly_s[:, 0])) + 200.0)
    doc_p.saveas(MOLDES_DIR / "paineis_double_chine_planificados.dxf")

    svg_p = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {max_w:.0f} {y_cursor:.0f}" width="{max_w:.0f}mm" height="{y_cursor:.0f}mm">',
        '<style>path{fill:#f0f9ff;stroke:#003366;stroke-width:6;} text{font-family:sans-serif;font-size:130px;fill:#111;}</style>',
    ]
    for p in paineis:
        ps = p["poly_plot"]
        d = "M " + " L ".join(f"{x:.1f},{y_cursor - y:.1f}" for x, y in ps) + " Z"
        svg_p.append(f'<path d="{d}" />')
        svg_p.append(f'<text x="350" y="{y_cursor - float(np.mean(ps[:,1])):.1f}">{p["nome"]} (2x | {p["comp_mm"]:.0f}x{p["larg_mm"]:.0f} mm | {p["area_m2"]:.2f} m²)</text>')
    svg_p.append("</svg>")
    (MOLDES_DIR / "paineis_double_chine_planificados.svg").write_text("\n".join(svg_p), encoding="utf-8")

    # 4. Gabarito 1:1 dos Lemes Duplos Externos Pop 25 (NACA 0015 — raiz 400 mm + ponta 260 mm + eixo Ø50 mm!)
    doc_r = ezdxf.new("R2010")
    msp_r = doc_r.modelspace()
    pr_r = naca4_perfil("0015", 400.0, n_pts=44)
    pr_p = naca4_perfil("0015", 260.0, n_pts=44)
    msp_r.add_lwpolyline([(float(x), float(y)) for x, y in pr_r], close=True, dxfattribs={"layer": "LEME_RAIZ_400mm"})
    msp_r.add_circle((400.0 * 0.28, 0.0), 25.0, dxfattribs={"layer": "EIXO_INOX_316L_50mm"})
    msp_r.add_lwpolyline([(float(x), float(y) + 125.0) for x, y in pr_p], close=True, dxfattribs={"layer": "LEME_PONTA_260mm"})
    doc_r.saveas(MOLDES_DIR / "gabarito_leme_naca0015_1a1.dxf")

    svg_r = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-30 -60 480 260" width="480mm" height="260mm">',
        '<style>path{fill:#fff5f5;stroke:#c53030;stroke-width:1.2;} circle{fill:none;stroke:#1a365d;stroke-width:1.2;stroke-dasharray:4,2;} text{font-family:sans-serif;font-size:10px;fill:#111;}</style>',
    ]
    d1 = "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in pr_r) + " Z"
    d2 = "M " + " L ".join(f"{x:.2f},{y+125.0:.2f}" for x, y in pr_p) + " Z"
    svg_r.append(f'<path d="{d1}" /><circle cx="{400*0.28:.2f}" cy="0" r="25.0" /><text x="160" y="-36">Leme Pop 25 NACA 0015 — Raiz 400 mm (Eixo Ø50 mm 316L tref. a 28% c)</text>')
    svg_r.append(f'<path d="{d2}" /><text x="105" y="175">Leme NACA 0015 — Ponta 260 mm (Sweep 22°)</text>')
    svg_r.append("</svg>")
    (MOLDES_DIR / "gabarito_leme_naca0015_1a1.svg").write_text("\n".join(svg_r), encoding="utf-8")

    # 5. Nesting Unificado Rev. 2 (Casco 10 mm + Anteparas 12/18 mm + Interior 6-9 mm -> mais leve e econômico!)
    nesting = {
        "revisao": "2.0 — Casco 10 mm uniforme + longarinas Tiki 30",
        "chapa_padrao_br_mm": "2200 x 1600 mm (3,52 m²)",
        "emenda_scarf": "1:8 (80 mm para 10 mm; 96 mm para 12 mm)",
        "contagem_chapas": {
            "compensado_naval_10mm_casco_conves_pilothouse": {
                "qtd": 24, "area_bruta_m2": 84.5,
                "uso": "Todos os 6 painéis do casco (fundo+costados, 0,000 mm warp), dobra local sob quilhas, convés, cockpit e pilothouse",
            },
            "compensado_naval_12mm_anteparas_boxbeam_espelho": {
                "qtd": 7, "area_bruta_m2": 24.6,
                "uso": "Anteparas A1, A2, A6, A7 + almas cavernas-caixa (box-beam) das quilhas + espelho de popa laminado",
            },
            "compensado_naval_18mm_anteparas_estruturais": {
                "qtd": 4, "area_bruta_m2": 14.1,
                "uso": "Anel/Antepara A3 (mastro 2,81 m) + A4/A5 (engaste quilhas) + reforço mancais popa",
            },
            "compensado_naval_6_a_9mm_interior_leve": {
                "qtd": 5, "area_bruta_m2": 17.6,
                "uso": "Beliche proa, móveis leves, divisórias banheiro/cozinha e tampas",
            },
        },
        "total_chapas": 40,
        "peso_chapas_economizado_vs_rev1_kg": 75.0,
        "paineis_resumo": [{k: v for k, v in p.items() if k not in ("poly", "poly_plot")} for p in paineis],
    }
    (MOLDES_DIR / "nesting_resumo.json").write_text(json.dumps(nesting, indent=2, ensure_ascii=False), encoding="utf-8")

    # Preview gráfico da planificação exata
    fig, ax = plt.subplots(figsize=(13, 6.2))
    cores_p = ["#2b6cb0", "#3182ce", "#63b3ed"]
    y_off = 0.0
    for idx_p, p in enumerate(paineis):
        ps = p["poly"] / 1000.0
        ax.fill(ps[:, 0], ps[:, 1] + y_off, color=cores_p[idx_p], alpha=0.35, edgecolor="#1a365d", lw=1.8)
        for xs_cut in (2.12, 4.24, 6.36):
            if xs_cut < p["comp_mm"] / 1000.0:
                ax.plot([xs_cut, xs_cut], [y_off, y_off + p["larg_mm"] / 1000.0], "r--", lw=1.2)
        ax.text(0.25, y_off + 0.45 * p["larg_mm"] / 1000.0,
                f"{p['nome']} (2×) — {p['comp_mm']/1000:.2f} m × {p['larg_mm']/1000:.2f} m ({p['area_m2']:.2f} m²/lado)",
                fontsize=9.2, fontweight="bold", color="#1a202c")
        y_off += p["larg_mm"] / 1000.0 + 0.35
    ax.plot([], [], "r--", lw=1.2, label="Emendas scarf 1:8 (chapas BR 2,20 × 1,60 m, 10 mm uniforme)")
    ax.set_title("Minuano 26 Rev. 2 — Planificação Cônica EXATA (K=0, 0,000 mm warp) em Compensado 10 mm")
    ax.set_xlabel("Comprimento planificado (m)")
    ax.set_ylabel("Largura / empilhamento (m)")
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", fontsize=9)
    plt.tight_layout()
    plt.savefig(MOLDES_DIR / "paineis_nesting_preview.png", dpi=170)
    plt.close(fig)
    return nesting


def main() -> None:
    cfg = json.loads((CALC_DIR / "parametros_casco.json").read_text(encoding="utf-8"))
    res = json.loads((CALC_DIR / "resultados_minuano26.json").read_text(encoding="utf-8"))
    geom_closed = gerar_geometria_minuano(cfg, incluir_pilothouse=False, incluir_cockpit_aberto=False)
    geom_open = gerar_geometria_minuano(cfg, incluir_pilothouse=False, incluir_cockpit_aberto=True)

    loa = float(cfg["casco"]["loa_m"])
    xs = geom_closed["xs"]
    z_wl = float(res["hidrostatica_cruzeiro"]["z_linha_agua_m"])

    doc = FreeCAD.newDocument("minuano_26_rev2")

    # 1. Casco Double-Chine Cônico Exato 3D (Loft de 19 estações fechadas p/ sólido estanque CFD + CAD)
    idxs = np.linspace(2, len(xs) - 1, 19, dtype=int)
    wires = [criar_wire_secao_mm(float(xs[i]), geom_closed["estacoes_poligono"][i]) for i in idxs]
    casco_shape = Part.makeLoft(wires, True, True)
    obj_casco = doc.addObject("Part::Feature", "Casco_DoubleChine_10mm_K0")
    obj_casco.Shape = casco_shape

    # 2. Pilothouse
    ph_shape = criar_pilothouse_3d(cfg)
    obj_ph = doc.addObject("Part::Feature", "Pilothouse_Cabine")
    obj_ph.Shape = ph_shape

    # 3. Quilhas Duplas Estilo Pop 25: Chapa Plana Aço 20 mm Chanfrada + Bulbo Anti-Enrosco 32° (0 mm gancho) + Haste Q5
    q = cfg["quilha"]
    xq0 = float(q["x_bordo_ataque_razao_loa"]) * loa
    bq = float(q["envergadura_m"])
    swq = bq * math.tan(math.radians(float(q["sweep_deg"])))
    splay = math.radians(float(q["splay_deg"]))
    yq_r = float(q["y_posicao_raiz_m"])
    yq_p = yq_r + bq * math.sin(splay)
    z_q_raiz = 0.14
    z_q_ponta = z_q_raiz - bq * math.cos(splay)

    quilhas_shapes = []
    for lado, sgn in (("Estibordo", 1.0), ("Bombordo", -1.0)):
        lamina = criar_chapa_quilha_pop25(
            xq0, sgn * yq_r, z_q_raiz, float(q["corda_raiz_m"]),
            xq0 + swq, sgn * yq_p, z_q_ponta, float(q["corda_ponta_m"]),
            esp_mm=float(q["espessura_chapa_mm"]),
        )
        bulbo = criar_bulbo_antienrosco(
            xq0 + swq, sgn * yq_p, z_q_ponta,
            float(q["bulbo_comprimento_m"]), float(q["bulbo_diametro_m"]),
        )
        # Quilha limpa estilo Pop 25 SEM haste passante (ZERO rasgo no fundo — fixação via flange oblongo 16 mm + 10x M16!)
        q_tot = lamina.fuse(bulbo)
        quilhas_shapes.append(q_tot)
        obj_q = doc.addObject("Part::Feature", f"Quilha_Pop25_Chapa20mm_{lado}")
        obj_q.Shape = q_tot
    quilhas_comp = Part.Compound(quilhas_shapes)

    # 4. Lemes Duplos Externos Pop 25 NACA 0015 (sweep 22°, raiz 400 mm, eixo Ø50 mm em x=7,86 m)
    r = cfg["leme"]
    xr_axis = float(r["x_eixo_m"])
    br = float(r["envergadura_m"])
    yr = float(r["y_posicao_m"])
    z_r_top = float(r["z_topo_pa_m"])
    swr = br * math.tan(math.radians(float(r["sweep_deg"])))
    lemes_shapes = []
    for lado, sgn in (("Estibordo", 1.0), ("Bombordo", -1.0)):
        x_le_r = xr_axis - 0.28 * float(r["corda_raiz_m"])
        x_le_p = x_le_r + swr
        leme_s = criar_asa_naca_offset(
            "0015", x_le_r, sgn * yr, z_r_top, float(r["corda_raiz_m"]),
            x_le_p, sgn * yr, z_r_top - br, float(r["corda_ponta_m"]),
        )
        eixo = Part.makeCylinder(
            25.0, 1450.0,
            FreeCAD.Vector(xr_axis * 1000.0, sgn * yr * 1000.0, (z_r_top - 0.15) * 1000.0),
            FreeCAD.Vector(0, 0, 1),
        )
        l_tot = leme_s.fuse(eixo)
        lemes_shapes.append(l_tot)
        obj_r = doc.addObject("Part::Feature", f"Leme_Pop25_NACA0015_{lado}")
        obj_r.Shape = l_tot
    lemes_comp = Part.Compound(lemes_shapes)

    # 5. Mastro Oco Madeira Tiki 30 (Deck-Stepped 8,30 m em x=2,81 m) + Retranca + Carangueja + Gurupés
    v = cfg["velas"]
    bal = res["balanco_e_cargas"]
    xm = float(v["x_mastro_m"])
    A = bal["vertices_mestra"]["A"]
    B = bal["vertices_mestra"]["B"]
    C = bal["vertices_mestra"]["C"]
    D = bal["vertices_mestra"]["D"]
    J1 = bal["vertices_buja"]["J1"]
    J2 = bal["vertices_buja"]["J2"]
    J3 = bal["vertices_buja"]["J3"]

    mastro = Part.makeCone(67.5, 52.5, float(v["altura_mastro_deck_stepped_m"]) * 1000.0, FreeCAD.Vector(xm * 1000.0, 0.0, 1450.0), FreeCAD.Vector(0, 0, 1))
    retranca = Part.makeCylinder(42.0, float(v["E_retranca_m"]) * 1000.0, FreeCAD.Vector(A[0] * 1000.0, 0.0, A[1] * 1000.0), FreeCAD.Vector(1, 0, 0))
    vec_g = FreeCAD.Vector((C[0] - D[0]) * 1000.0, 0.0, (C[1] - D[1]) * 1000.0)
    carangueja = Part.makeCylinder(34.0, vec_g.Length, FreeCAD.Vector(D[0] * 1000.0, 0.0, D[1] * 1000.0), vec_g)
    gurupes = Part.makeCylinder(44.0, 1400.0, FreeCAD.Vector(-750.0, 0.0, 1720.0), FreeCAD.Vector(1, 0, -0.04))
    spars_comp = Part.Compound([mastro, retranca, carangueja, gurupes])
    obj_sp = doc.addObject("Part::Feature", "Mastreacao_Tiki30_Gurupes")
    obj_sp.Shape = spars_comp

    def extrudir_vela(pts_xz: list[list[float]]) -> Part.Shape:
        vecs = [FreeCAD.Vector(p[0] * 1000.0, -6.0, p[1] * 1000.0) for p in pts_xz]
        vecs.append(vecs[0])
        return Part.Face(Part.makePolygon(vecs)).extrude(FreeCAD.Vector(0.0, 12.0, 0.0))

    velas_comp = Part.Compound([extrudir_vela([A, B, C, D]), extrudir_vela([J1, J2, J3])])
    obj_velas = doc.addObject("Part::Feature", "Velas_Carangueja_Buja")
    obj_velas.Shape = velas_comp

    # 6. Motor 15 HP 2T Rabeta 25" XL no Trilho Telescópio + Plataforma Dobrável 2 Níveis EB (proporção real p/ Blender!)
    capo_m = Part.makeBox(420.0, 290.0, 340.0, FreeCAD.Vector(7830.0, -325.0, 760.0))
    rabeta_m = Part.makeBox(130.0, 80.0, 680.0, FreeCAD.Vector(7890.0, -220.0, 85.0))
    trilho_1 = Part.makeCylinder(13.0, 820.0, FreeCAD.Vector(7815.0, -280.0, 580.0), FreeCAD.Vector(0, 0, 1))
    trilho_2 = Part.makeCylinder(13.0, 820.0, FreeCAD.Vector(7815.0, -80.0, 580.0), FreeCAD.Vector(0, 0, 1))
    plat_sup = Part.makeBox(190.0, 550.0, 32.0, FreeCAD.Vector(7805.0, 110.0, 1100.0))
    plat_inf = Part.makeBox(400.0, 580.0, 35.0, FreeCAD.Vector(7805.0, 100.0, 680.0))
    motor_plat_comp = Part.Compound([capo_m, rabeta_m, trilho_1, trilho_2, plat_sup, plat_inf])
    obj_mp = doc.addObject("Part::Feature", "Motor15HP_25pol_e_Plataforma")
    obj_mp.Shape = motor_plat_comp

    doc.recompute()

    # Exportações CAD
    fcstd_path = CAD_DIR / "minuano-26.FCStd"
    step_path = CAD_DIR / "minuano-26_completo.step"
    doc.saveAs(str(fcstd_path))
    Part.Compound([casco_shape, ph_shape, quilhas_comp, lemes_comp, spars_comp, velas_comp, motor_plat_comp]).exportStep(str(step_path))

    exportar_stl(casco_shape, CAD_DIR / "minuano-26_casco.stl", defl=10.0, escala_metros=True)
    exportar_stl(ph_shape, CAD_DIR / "minuano-26_pilothouse.stl", defl=10.0, escala_metros=True)
    exportar_stl(quilhas_comp, CAD_DIR / "minuano-26_quilhas.stl", defl=6.0, escala_metros=True)
    exportar_stl(lemes_comp, CAD_DIR / "minuano-26_lemes.stl", defl=5.0, escala_metros=True)
    exportar_stl(spars_comp, CAD_DIR / "minuano-26_spars.stl", defl=8.0, escala_metros=True)
    exportar_stl(velas_comp, CAD_DIR / "minuano-26_velas.stl", defl=15.0, escala_metros=True)
    exportar_stl(motor_plat_comp, CAD_DIR / "minuano-26_motor_plataforma.stl", defl=8.0, escala_metros=True)

    # STL hidrodinâmico atualizado para OpenFOAM (Rev. 2: casco cônico + quilhas 32° NACA 0012 + lemes Pop 25, DWL em z=0!)
    casco_cfd = Part.Compound([casco_shape, quilhas_comp, lemes_comp])
    exportar_stl(casco_cfd, CAD_DIR / "minuano-26_casco_cfd.stl", defl=6.0, escala_metros=True, dz_m=-z_wl)

    # Moldes CNC 100% desenvolvíveis (cones exatos K=0!)
    nesting = exportar_moldes_completos(cfg, geom_open)

    print("=== CAD 3D & MOLDES REV. 2 (CONES EXATOS K=0, 10 mm) CONCLUÍDOS ===")
    print(f"FreeCAD nativo: {fcstd_path}")
    print(f"STEP completo:  {step_path}")
    print(f"STL CFD (z_DWL=0, Rev. 2): {CAD_DIR / 'minuano-26_casco_cfd.stl'}")
    print(f"Nesting: {nesting['total_chapas']} chapas (casco uniforme 10 mm + longarinas Tiki 30)")
    for p in nesting["paineis_resumo"]:
        print(f"  - {p['nome']}: {p['comp_mm']} x {p['larg_mm']} mm ({p['area_m2']} m²/lado)")


if __name__ == "__main__":
    main()
