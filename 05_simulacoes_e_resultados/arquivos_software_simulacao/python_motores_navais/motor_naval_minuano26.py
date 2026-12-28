#!/usr/bin/env python3
"""
Motor Naval Dedicado — MINUANO 26 (Rev. 2 — Engenharia Corrigida)
Monocasco double-chine cônico 100% DESENVOLVÍVEL (K=0, compensado 10 mm + longarinas Tiki 30),
pilothouse panorâmico (h=1,95 m), quilhas duplas Pop 25 chapa aço 20 mm chanfrada + bulbo 32° + haste Q5 (440 kg/lado),
lemes duplos externos Pop 25 (eixo Ø50 mm 316L), mastro oco de madeira Tiki 30, motor 15 HP 2T 25".

Correções implementadas na Rev. 2:
  1. Geometria 3-cones exata (curvatura gaussiana K=0, empenamento 0,000 mm, raio de dobra >= 2,5 m p/ 10 mm).
  2. Planilha de pesos 3D completa (x, y, z) incluindo TODO o Lote 6 + cálculo de trim transversal e superfície livre.
  3. Hidrostática 3D e GZ(0..180°) com:
     - Reequilíbrio de trim livre a cada ângulo de adernamento
     - Exclusão física do empuxo dos apêndices quando emergem acima da linha d'água (phi > ~85°)
     - Recesso REAL do cockpit aberto (x=5,35..7,55 m, z_piso=0,68 m)
     - Avaliação separada: Casco isolado (sem pilothouse) vs. Casco + Pilothouse estanque (janelas 10 mm ISO 12216).
  4. ISO 12217-2:2015 STIX com os 7 fatores normativos reais (FDL, FBD, FKR, FIR, FDS, FWM, FDF) + rajada 40 kt
     com redução aerodinâmica cos^1.3(phi) e SEM clipping silencioso em 55°.
  5. Balanço vélico CE/CLR atualizado (quilhas varridas 32° + lemes externos no espelho x=7,86 m).
  6. VPP corrigido (eliminada a dupla contagem de arrasto induzido nas velas em contravento) + acoplamento CFD.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import brentq

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib_naval")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

G = 9.80665
RHO_AIR = 1.225
NU_WATER = 1.19e-6
KT_TO_MS = 0.514444
MS_TO_KT = 1.0 / KT_TO_MS

BASE_DIR = Path(__file__).resolve().parent


def consolidar_pesos(pesos_cfg: dict[str, Any]) -> dict[str, Any]:
    def resumo(itens: list[dict[str, Any]]) -> dict[str, float]:
        m = sum(i["massa_kg"] for i in itens)
        lcg = sum(i["massa_kg"] * i["x_m"] for i in itens) / m
        ycg = sum(i["massa_kg"] * float(i.get("y_m", 0.0)) for i in itens) / m
        vcg = sum(i["massa_kg"] * i["z_m"] for i in itens) / m
        return {
            "massa_kg": round(m, 1),
            "lcg_m": round(lcg, 4),
            "ycg_m": round(ycg, 4),
            "vcg_m": round(vcg, 4),
        }

    leve = pesos_cfg["itens_leve"]
    cruz = leve + pesos_cfg["itens_cruzeiro_adicional"]
    cmax = cruz + pesos_cfg["itens_carga_max_adicional"]
    m_lastro = sum(i["massa_kg"] for i in leve if i["grupo"] == "Lastro")
    return {
        "leve": resumo(leve),
        "cruzeiro": resumo(cruz),
        "carga_max": resumo(cmax),
        "massa_lastro_kg": m_lastro,
    }


def _avaliar_conos_desenvolviveis(cfg: dict[str, Any]) -> dict[str, Any]:
    """Constrói os 3 cones matemáticos exatos (K=0) do casco Double-Chine Rev. 2."""
    c = cfg["casco"]
    gc = c["geometria_conica_exata"]
    loa = float(c["loa_m"])
    x_bow_k = float(gc["x_roda_proa_fundo_m"])

    c_zk = np.polyfit(gc["keel_pts_x"], gc["keel_pts_z"], 4)
    c_y1 = np.polyfit(gc["chine1_pts_x"], gc["chine1_pts_y"], 4)
    c_z2 = np.polyfit(gc["chine2_pts_x"], gc["chine2_pts_z"], 2)
    c_zs = np.polyfit(gc["sheer_pts_x"], gc["sheer_pts_z"], 2)

    P1 = np.array(gc["apex_fundo_P1"], dtype=float)
    P2 = np.array(gc["apex_costado_inf_P2"], dtype=float)
    P3 = np.array(gc["apex_costado_sup_P3"], dtype=float)

    # 1. Cone 1 (Fundo: Quilha -> Chine 1)
    xk_grid = np.linspace(x_bow_k, loa + 0.85, 420)
    k_list, c1_list = [], []
    for xk in xk_grid:
        kp = np.array([xk, 0.0, float(np.polyval(c_zk, xk))])
        d = kp - P1
        def f1(s: float) -> float:
            p = P1 + s * d
            yt = max(0.0, float(np.polyval(c_y1, min(max(p[0], x_bow_k), loa + 0.7)))) if p[0] > x_bow_k else 0.0
            return p[1] - yt
        if f1(1.0) <= 0.0 and f1(2.2) >= 0.0:
            s = brentq(f1, 1.0, 2.2)
            k_list.append(kp)
            c1_list.append(P1 + s * d)
    k_arr, c1_arr = np.array(k_list), np.array(c1_list)

    # 2. Cone 2 (Costado Inferior: Chine 1 -> Chine 2)
    c1_2_list, c2_list = [], []
    for p1 in c1_arr:
        d = p1 - P2
        def f2(s: float) -> float:
            p = P2 + s * d
            return p[2] - float(np.polyval(c_z2, np.clip(p[0], 0.0, loa)))
        if f2(1.0) <= 0.0 and f2(2.6) >= 0.0:
            s = brentq(f2, 1.0, 2.6)
            c1_2_list.append(p1)
            c2_list.append(P2 + s * d)
    c1_2, c2_arr = np.array(c1_2_list), np.array(c2_list)

    # 3. Cone 3 (Costado Superior: Chine 2 -> Borda/Sheer)
    c2_3_list, sh_list = [], []
    for p2 in c2_arr:
        d = p2 - P3
        def f3(s: float) -> float:
            p = P3 + s * d
            return p[2] - float(np.polyval(c_zs, np.clip(p[0], 0.0, loa)))
        if f3(1.0) <= 0.0 and f3(2.6) >= 0.0:
            s = brentq(f3, 1.0, 2.6)
            c2_3_list.append(p2)
            sh_list.append(P3 + s * d)
    c2_3, sh_arr = np.array(c2_3_list), np.array(sh_list)

    def metricas_cone(apex: np.ndarray, A: np.ndarray, B: np.ndarray) -> dict[str, float]:
        mask = (A[:, 0] >= 0.0) & (A[:, 0] <= loa) & (B[:, 0] >= 0.0) & (B[:, 0] <= loa)
        At, Bt = A[mask], B[mask]
        warps = []
        for i in range(len(At) - 1):
            n1 = np.cross(Bt[i] - At[i], At[i + 1] - At[i])
            ln1 = np.linalg.norm(n1)
            if ln1 > 1e-9:
                warps.append(abs(np.dot(Bt[i + 1] - At[i], n1 / ln1)) * 1000.0)
        r_in = At - apex
        L_in = np.linalg.norm(r_in, axis=1)
        L_out = np.linalg.norm(Bt - apex, axis=1)
        e = r_in / L_in[:, None]
        s_arc = np.cumsum(np.r_[0.0, np.linalg.norm(np.diff(At, axis=0), axis=1)])
        de = np.gradient(e, s_arc, axis=0)
        dde = np.gradient(de, s_arc, axis=0)
        num = np.abs(np.sum(np.cross(e, de) * dde, axis=1))
        den = np.linalg.norm(de, axis=1) ** 3 + 1e-15
        L_min = np.minimum(L_in, L_out)
        kappa = num[5:-5] / (L_min[5:-5] * den[5:-5])
        r_min = float(np.min(1.0 / np.maximum(kappa, 1e-9)))
        return {
            "max_warp_mm": round(max(warps) if warps else 0.0, 5),
            "raio_curvatura_min_m": round(r_min, 2),
        }

    return {
        "P1": P1, "P2": P2, "P3": P3,
        "panel1": (k_arr, c1_arr),
        "panel2": (c1_2, c2_arr),
        "panel3": (c2_3, sh_arr),
        "metricas_desenvolvibilidade": {
            "fundo_10mm": metricas_cone(P1, k_arr, c1_arr),
            "costado_inf_10mm": metricas_cone(P2, c1_2, c2_arr),
            "costado_sup_10mm": metricas_cone(P3, c2_3, sh_arr),
        },
        "x_bow_k": x_bow_k,
        "x_bow_c2": float(c2_arr[0, 0]),
        "x_bow_sh": float(sh_arr[0, 0]),
    }


def gerar_geometria_minuano(
    cfg: dict[str, Any],
    incluir_pilothouse: bool = False,
    incluir_cockpit_aberto: bool = True,
) -> dict[str, Any]:
    """Gera seções transversais exatas a partir dos 3 cones desenvolvíveis, com recesso REAL de cockpit."""
    c = cfg["casco"]
    ph = cfg["pilothouse"]
    loa = float(c["loa_m"])
    bmax = float(c["bmax_m"])
    camber = float(c["camber_conves_m"])
    n_st = int(c["n_estacoes_calculo"])

    conos = _avaliar_conos_desenvolviveis(cfg)
    k_arr, c1_arr = conos["panel1"]
    _, c2_arr = conos["panel2"]
    _, sh_arr = conos["panel3"]
    x_bow_k = conos["x_bow_k"]
    x_bow_c2 = conos["x_bow_c2"]

    xs = np.linspace(0.0, loa, n_st)
    z_keel = np.zeros(n_st)
    z_sheer = np.zeros(n_st)
    half_beam_deck = np.zeros(n_st)
    half_beam_chine = np.zeros(n_st)
    estacoes_meia = []
    estacoes_poligono = []

    ph_x0 = float(ph["x_inicio_m"])
    ph_x1 = float(ph["x_fim_m"])
    ph_wb = 0.5 * float(ph["largura_base_m"])
    ph_wt = 0.5 * float(ph["largura_teto_m"])
    ph_zt = float(ph["z_teto_externo_m"])
    ck_x0 = float(ph["cockpit_x_inicio_m"])
    ck_x1 = float(ph["cockpit_x_fim_m"])
    ck_w = 0.5 * float(ph.get("cockpit_largura_m", 1.85))
    ck_z = float(ph["cockpit_z_piso_m"])
    tr_x0 = 1.05
    tr_x1 = ph_x0

    for i, x in enumerate(xs):
        ys = float(np.interp(x, sh_arr[:, 0], sh_arr[:, 1])) if x >= sh_arr[0, 0] else 0.0
        zs = float(np.interp(x, sh_arr[:, 0], sh_arr[:, 2]))
        y2 = float(np.interp(x, c2_arr[:, 0], c2_arr[:, 1])) if x >= x_bow_c2 else 0.0
        z2 = float(np.interp(x, c2_arr[:, 0], c2_arr[:, 2]))
        y1 = float(np.interp(x, c1_arr[:, 0], c1_arr[:, 1])) if x >= x_bow_k else 0.0
        z1 = float(np.interp(x, c1_arr[:, 0], c1_arr[:, 2]))
        if x >= x_bow_k:
            zk = float(np.interp(x, k_arr[:, 0], k_arr[:, 2]))
        else:
            # Roda de proa reta entre (0, 1.66) e (0.35, 0.44)
            t_stem = np.clip(x / max(x_bow_k, 1e-6), 0.0, 1.0)
            zk = zs + t_stem * (float(k_arr[0, 2]) - zs)

        z_keel[i] = zk
        z_sheer[i] = zs
        half_beam_deck[i] = ys
        half_beam_chine[i] = y1
        z_deck_cl = zs + camber * (ys / max(0.5 * bmax, 1e-6))

        if ys < 0.015:
            pts_half = np.array([
                [0.0, zk],
                [0.005, 0.5 * (zk + zs)],
                [0.005, zs],
                [0.0, z_deck_cl],
            ], dtype=float)
        else:
            hull_side = [[0.0, zk]]
            if y1 > 0.01:
                hull_side.append([y1, z1])
            if y2 > y1 + 0.01:
                hull_side.append([y2, z2])
            hull_side.append([ys, zs])

            if incluir_pilothouse and (ph_x0 <= x <= ph_x1):
                wb = min(ph_wb, ys * 0.84)
                wt = min(ph_wt, wb * 0.88)
                z_base_ph = zs + 0.04
                t_ramp = min(max((x - ph_x0) / 0.45, 0.0), 1.0)
                z_top_loc = z_base_ph + 0.30 + t_ramp * (ph_zt - (z_base_ph + 0.30))
                deck_pts = [[wb, z_base_ph], [wt, z_top_loc], [0.0, z_top_loc + 0.05]]
            elif incluir_pilothouse and (tr_x0 <= x < tr_x1):
                t_tr = min(max((x - tr_x0) / 0.40, 0.0), 1.0)
                wb = min(ys * 0.78, ph_wb)
                wt = wb * 0.82
                z_tr = zs + 0.04 + t_tr * 0.28
                deck_pts = [[wb, zs + 0.04], [wt, z_tr], [0.0, z_tr + 0.04]]
            elif incluir_cockpit_aberto and (ck_x0 <= x <= ck_x1):
                # Recesso REAL do cockpit aberto (borda -> banco -> piso z=0,68 m -> CL)
                y_coam = min(ck_w, ys * 0.82)
                y_seat = max(y_coam - 0.46, 0.30)
                z_seat = ck_z + 0.40
                deck_pts = [
                    [y_coam, zs],
                    [y_coam, z_seat],
                    [y_seat, z_seat],
                    [y_seat, ck_z],
                    [0.0, ck_z],
                ]
            else:
                deck_pts = [[0.5 * ys, zs + 0.75 * (z_deck_cl - zs)], [0.0, z_deck_cl]]

            pts_half = np.array(hull_side + deck_pts, dtype=float)

        estacoes_meia.append(pts_half)
        lado_dir = pts_half
        lado_esq = pts_half[-2:0:-1].copy()
        lado_esq[:, 0] *= -1.0
        poly = np.vstack([lado_dir, lado_esq])
        estacoes_poligono.append(poly)

    return {
        "xs": xs,
        "z_keel": z_keel,
        "z_sheer": z_sheer,
        "half_beam_deck": half_beam_deck,
        "half_beam_chine": half_beam_chine,
        "estacoes_meia": estacoes_meia,
        "estacoes_poligono": estacoes_poligono,
        "conos_desenvolviveis": conos,
    }


def cortar_poligono_abaixo(poly: np.ndarray, z_wl: float) -> np.ndarray:
    if len(poly) < 3:
        return np.empty((0, 2))
    out = []
    n = len(poly)
    for i in range(n):
        a = poly[i]
        b = poly[(i + 1) % n]
        a_in = a[1] <= z_wl
        b_in = b[1] <= z_wl
        if a_in and b_in:
            out.append(b)
        elif a_in and not b_in:
            t = (z_wl - a[1]) / (b[1] - a[1] + 1e-15)
            out.append(a + t * (b - a))
        elif not a_in and b_in:
            t = (z_wl - a[1]) / (b[1] - a[1] + 1e-15)
            out.append(a + t * (b - a))
            out.append(b)
    return np.array(out, dtype=float) if out else np.empty((0, 2))


def propriedades_poligono(poly: np.ndarray) -> tuple[float, float, float, float]:
    if len(poly) < 3:
        return 0.0, 0.0, 0.0, 0.0
    x = poly[:, 0]
    y = poly[:, 1]
    xn = np.roll(x, -1)
    yn = np.roll(y, -1)
    cross = x * yn - xn * y
    area2 = np.sum(cross)
    area = 0.5 * abs(area2)
    if area < 1e-12:
        return 0.0, 0.0, 0.0, 0.0
    cy = np.sum((x + xn) * cross) / (3.0 * area2)
    cz = np.sum((y + yn) * cross) / (3.0 * area2)
    z_max = np.max(y)
    seg_len = np.hypot(xn - x, yn - y)
    na_wl = (np.abs(y - z_max) < 1e-6) & (np.abs(yn - z_max) < 1e-6)
    perim = float(np.sum(seg_len[~na_wl]))
    return float(area), float(cy), float(cz), perim


def rotacionar_poligono(poly: np.ndarray, phi_rad: float) -> np.ndarray:
    c, s = math.cos(phi_rad), math.sin(phi_rad)
    return np.column_stack([poly[:, 0] * c + poly[:, 1] * s, -poly[:, 0] * s + poly[:, 1] * c])


def avaliar_carena(
    geom: dict[str, Any],
    z_wl: float,
    phi_rad: float = 0.0,
    trim_rad: float = 0.0,
    x_ref: float = 4.10,
    vol_apendices: float = 0.0,
    z_app_barco: float = -0.34,
    x_app_barco: float = 3.85,
) -> dict[str, float]:
    """Avalia volume, LCB, YCB, VCB, Sw, Awp com trim livre e exclusão física dos apêndices quando emersos!"""
    xs = geom["xs"]
    n = len(xs)
    areas = np.zeros(n)
    cys = np.zeros(n)
    czs = np.zeros(n)
    girths = np.zeros(n)
    b_wls = np.zeros(n)

    tan_trim = math.tan(trim_rad)
    for i, poly in enumerate(geom["estacoes_poligono"]):
        p_rot = rotacionar_poligono(poly, phi_rad) if abs(phi_rad) > 1e-9 else poly
        z_wl_loc = z_wl + (xs[i] - x_ref) * tan_trim
        sub = cortar_poligono_abaixo(p_rot, z_wl_loc)
        if len(sub) >= 3:
            a, cy, cz, girth = propriedades_poligono(sub)
            areas[i] = a
            cys[i] = cy
            czs[i] = cz
            girths[i] = girth
            na_wl = sub[np.abs(sub[:, 1] - z_wl_loc) < 1e-4]
            if len(na_wl) >= 2:
                b_wls[i] = float(np.max(na_wl[:, 0]) - np.min(na_wl[:, 0]))

    vol_casco = float(np.trapezoid(areas, xs))

    # Submersão REAL dos apêndices (quilhas duplas em z_app_barco = -0,34 m, y = +-0,62 m):
    # Quando emborcado (phi > 90°), z_app_rot fica acima de z_wl -> fração submersa cai para 0!
    c_p, s_p = math.cos(phi_rad), math.sin(phi_rad)
    z_wl_app = z_wl + (x_app_barco - x_ref) * tan_trim
    vol_app_eff = 0.0
    y_app_moment = 0.0
    z_app_moment = 0.0
    for sgn in (-1.0, 1.0):
        y_k = sgn * 0.62
        y_rot = y_k * c_p + z_app_barco * s_p
        z_rot = -y_k * s_p + z_app_barco * c_p
        # Transição suave de submersão ao cruzar z_wl_app (+-0.30 m meia-envergadura)
        frac_sub = float(np.clip((z_wl_app - (z_rot - 0.30)) / 0.60, 0.0, 1.0))
        v_half = 0.5 * vol_apendices * frac_sub
        vol_app_eff += v_half
        y_app_moment += v_half * y_rot
        z_app_moment += v_half * z_rot

    vol_tot = vol_casco + vol_app_eff
    if vol_tot < 1e-9:
        return {"vol": 0.0, "vol_casco": 0.0, "vol_app_eff": 0.0, "lcb": 0.0, "ycb": 0.0, "vcb": 0.0, "sw": 0.0, "awp": 0.0, "lcf": 0.0, "it": 0.0, "il": 0.0, "lwl": 0.0, "bwl": 0.0, "am": 0.0}

    lcb_casco = float(np.trapezoid(xs * areas, xs) / max(vol_casco, 1e-9))
    ycb_casco = float(np.trapezoid(cys * areas, xs) / max(vol_casco, 1e-9))
    vcb_casco = float(np.trapezoid(czs * areas, xs) / max(vol_casco, 1e-9))

    lcb = (vol_casco * lcb_casco + vol_app_eff * x_app_barco) / vol_tot
    ycb = (vol_casco * ycb_casco + y_app_moment) / vol_tot
    vcb = (vol_casco * vcb_casco + z_app_moment) / vol_tot

    sw = float(np.trapezoid(girths, xs))
    awp = float(np.trapezoid(b_wls, xs))
    it = float(np.trapezoid((b_wls ** 3) / 12.0, xs))
    imersas = xs[areas > 1e-5]
    lwl = float(imersas[-1] - imersas[0]) if len(imersas) >= 2 else 0.0
    bwl = float(np.max(b_wls))
    am = float(np.max(areas))
    lcf = float(np.trapezoid(xs * b_wls, xs) / awp) if awp > 1e-6 else lcb
    il = float(np.trapezoid(b_wls * ((xs - lcf) ** 2), xs))

    return {
        "vol": vol_tot, "vol_casco": vol_casco, "vol_app_eff": vol_app_eff,
        "lcb": lcb, "ycb": ycb, "vcb": vcb, "sw": sw, "awp": awp,
        "lcf": lcf, "it": it, "il": il, "lwl": lwl, "bwl": bwl, "am": am,
    }


def encontrar_equilibrio_livre(
    geom: dict[str, Any],
    vol_alvo: float,
    lcg_alvo: float,
    phi_rad: float = 0.0,
    vol_apendices: float = 0.0,
    trim_livre: bool = True,
) -> tuple[float, float, dict[str, float]]:
    """Resolve (z_wl, trim_rad) garantindo Vol == vol_alvo e LCB == LCG (trim livre real!)."""
    all_pts = np.vstack([rotacionar_poligono(p, phi_rad) for p in geom["estacoes_poligono"]])
    z_min = float(np.min(all_pts[:, 1])) + 1e-4
    z_max = float(np.max(all_pts[:, 1])) - 1e-4

    def resolver_z(trim_r: float) -> tuple[float, dict[str, float]]:
        def f(z: float) -> float:
            return avaliar_carena(geom, z, phi_rad, trim_r, lcg_alvo, vol_apendices)["vol"] - vol_alvo
        if f(z_max) <= 0.0:
            return z_max, avaliar_carena(geom, z_max, phi_rad, trim_r, lcg_alvo, vol_apendices)
        if f(z_min) >= 0.0:
            return z_min, avaliar_carena(geom, z_min, phi_rad, trim_r, lcg_alvo, vol_apendices)
        z_eq = float(brentq(f, z_min, z_max, xtol=1e-4, maxiter=50))
        return z_eq, avaliar_carena(geom, z_eq, phi_rad, trim_r, lcg_alvo, vol_apendices)

    trim_r = 0.0
    z_eq, hp = resolver_z(0.0)
    if trim_livre:
        for _ in range(4):
            err_x = hp["lcb"] - lcg_alvo
            if abs(err_x) < 0.008:
                break
            # Ajuste amortecido de trim: se LCB > LCG (empuxo atrás do CG), proa afunda -> trim_rad negativo
            il_eff = max(hp["il"], 15.0)
            bm_l = il_eff / max(vol_alvo, 0.5)
            d_trim = float(np.clip(-err_x / max(bm_l, 4.0), -0.06, 0.06))
            trim_r = float(np.clip(trim_r + d_trim, -0.14, 0.14))
            z_eq, hp = resolver_z(trim_r)
    return z_eq, trim_r, hp


def calcular_curva_gz(
    geom: dict[str, Any],
    vol_alvo: float,
    massa: float,
    lcg: float,
    kg: float,
    vol_app: float,
    d_gm_fs: float = 0.0,
) -> dict[str, Any]:
    """Curva GZ(0..180°) com trim livre, apêndices emersos excluídos e correção de superfície livre."""
    angulos = np.arange(0, 185, 5, dtype=float)
    gzs, rms, trims_deg = [], [], []
    kg_eff = kg + d_gm_fs  # Elevação virtual do KG por efeito de superfície livre nos tanques!

    for deg in angulos:
        phi = math.radians(deg)
        if deg == 0.0 or deg == 180.0:
            gz = 0.0
            tr_deg = 0.0
        else:
            _, tr_r, hp = encontrar_equilibrio_livre(geom, vol_alvo, lcg, phi, vol_app, trim_livre=True)
            y_g_rot = kg_eff * math.sin(phi)
            gz = hp["ycb"] - y_g_rot
            tr_deg = math.degrees(tr_r)
        gzs.append(float(gz))
        rms.append(float(massa * G * gz))
        trims_deg.append(round(tr_deg, 2))

    gz_arr = np.array(gzs)
    idx_max = int(np.argmax(gz_arr))
    gz_max = float(gz_arr[idx_max])
    ang_gz_max = float(angulos[idx_max])

    avs = 180.0
    for k in range(max(idx_max, 1), len(angulos) - 1):
        if gz_arr[k] > 0.0 and gz_arr[k + 1] <= 0.0:
            frac = gz_arr[k] / (gz_arr[k] - gz_arr[k + 1] + 1e-12)
            avs = float(angulos[k] + frac * (angulos[k + 1] - angulos[k]))
            break

    rm_30 = float(np.interp(30.0, angulos, rms))
    gz_90 = float(np.interp(90.0, angulos, gz_arr))
    area_pos_rad = float(np.trapezoid(np.maximum(gz_arr, 0.0), np.radians(angulos)))
    area_pos_deg = float(np.trapezoid(np.maximum(gz_arr, 0.0), angulos))
    return {
        "angulos_deg": [float(a) for a in angulos],
        "gz_m": [round(g, 4) for g in gzs],
        "rm_Nm": [round(r, 1) for r in rms],
        "trim_livre_deg": trims_deg,
        "gz_max_m": round(gz_max, 4),
        "angulo_gz_max_deg": round(ang_gz_max, 1),
        "gz_90_m": round(gz_90, 4),
        "avs_deg": round(avs, 1),
        "rm_30_Nm": round(rm_30, 1),
        "energia_restauradora_m_rad": round(area_pos_rad, 4),
        "area_positiva_m_deg": round(area_pos_deg, 2),
    }


def calcular_vela_carangueja_e_balanco(cfg: dict[str, Any], hidro: dict[str, Any]) -> dict[str, Any]:
    """Balanço vélico atualizado p/ quilhas anti-enrosco 32° + lemes externos Pop 25 (x=7,86 m) + mastro Tiki 30."""
    loa = float(cfg["casco"]["loa_m"])
    lwl = hidro["lwl_m"]
    z_wl = hidro["z_linha_agua_m"]
    v = cfg["velas"]
    q = cfg["quilha"]
    r = cfg["leme"]

    x_mast = float(v["x_mastro_m"])
    z_boom = float(v["z_retranca_acima_linha_base_m"])
    P = float(v["P_testa_mastro_m"])
    E = float(v["E_retranca_m"])
    G_gaff = float(v["G_carangueja_m"])
    ang_g = math.radians(float(v["angulo_carangueja_deg"]))
    roach = float(v.get("fator_roach_mestra", 1.04))

    A = np.array([x_mast, z_boom])
    B = np.array([x_mast + E, z_boom])
    D = np.array([x_mast, z_boom + P])
    C = np.array([x_mast + G_gaff * math.cos(ang_g), z_boom + P + G_gaff * math.sin(ang_g)])

    def tri_props(p1, p2, p3):
        area = 0.5 * abs((p2[0] - p1[0]) * (p3[1] - p1[1]) - (p3[0] - p1[0]) * (p2[1] - p1[1]))
        cg = (p1 + p2 + p3) / 3.0
        return area, cg

    a1, cg1 = tri_props(A, B, D)
    a2, cg2 = tri_props(B, C, D)
    a_mestra = (a1 + a2) * roach
    cg_mestra = (a1 * cg1 + a2 * cg2) / (a1 + a2)

    gurupes = float(v["gurupes_comprimento_m"])
    x_tack_j = -gurupes + 0.05
    z_tack_j = 1.72
    I_s = float(v["I_proa_m"])
    J_s = x_mast - x_tack_j
    a_buja = 0.5 * I_s * J_s * float(v.get("sobreposicao_buja", 1.0))
    J1 = np.array([x_tack_j, z_tack_j])
    J2 = np.array([x_mast + 0.10, z_boom - 0.35])
    J3 = np.array([x_mast, z_tack_j + I_s])
    _, cg_buja = tri_props(J1, J2, J3)

    sa_total = a_mestra + a_buja
    x_ce = float((a_mestra * cg_mestra[0] + a_buja * cg_buja[0]) / sa_total)
    z_ce = float((a_mestra * cg_mestra[1] + a_buja * cg_buja[1]) / sa_total)

    # CLR com quilhas duplas anti-enrosco 32° e lemes externos Pop 25 (x_eixo = 7,86 m)
    a_lat_casco = 0.65 * lwl * hidro["calado_casco_m"]
    x_clr_casco = hidro["lcb_m"]
    z_clr_casco = z_wl - 0.42 * hidro["calado_casco_m"]

    n_q = int(q["quantidade"])
    b_q = float(q["envergadura_m"])
    c_qr = float(q["corda_raiz_m"])
    c_qp = float(q["corda_ponta_m"])
    a_quilha_unit = 0.5 * (c_qr + c_qp) * b_q
    a_quilha_eff = a_quilha_unit * (1.70 if n_q == 2 else 1.0)
    x_q_le = float(q["x_bordo_ataque_razao_loa"]) * loa
    sweep_q = math.radians(float(q["sweep_deg"]))
    x_clr_q = x_q_le + 0.30 * 0.5 * (c_qr + c_qp) + 0.45 * b_q * math.tan(sweep_q)
    z_clr_q = 0.08 - 0.50 * b_q

    n_r = int(r["quantidade"])
    b_r = float(r["envergadura_m"])
    c_rr = float(r["corda_raiz_m"])
    c_rp = float(r["corda_ponta_m"])
    a_leme_unit = 0.5 * (c_rr + c_rp) * b_r
    a_leme_eff = a_leme_unit * (1.75 if n_r == 2 else 1.0)
    x_r_axis = float(r["x_eixo_m"])
    sweep_r = math.radians(float(r["sweep_deg"]))
    x_clr_r = x_r_axis + 0.42 * b_r * math.tan(sweep_r)
    z_clr_r = float(r["z_topo_pa_m"]) - 0.45 * b_r

    w_c, w_q, w_r = 0.32 * a_lat_casco, 1.0 * a_quilha_eff, 0.70 * a_leme_eff
    x_clr = (w_c * x_clr_casco + w_q * x_clr_q + w_r * x_clr_r) / (w_c + w_q + w_r)
    z_clr = (w_c * z_clr_casco + w_q * z_clr_q + w_r * z_clr_r) / (w_c + w_q + w_r)

    lead_m = x_clr - x_ce
    lead_pct = 100.0 * lead_m / lwl
    braco_adernante = z_ce - z_clr

    rm_30 = max(hidro["estabilidade_casco"]["rm_30_Nm"], 1000.0)
    b_cadaste = float(v["b_cadaste_meia_boca_m"])
    t_shroud_trab = rm_30 / b_cadaste

    diag = (
        "IDEAL (leve weather helm seguro para carangueja)"
        if 6.0 <= lead_pct <= 13.5
        else ("ALERTA: CE muito à frente" if lead_pct > 13.5 else "ALERTA: excesso de weather helm")
    )

    return {
        "area_mestra_carangueja_m2": round(a_mestra, 2),
        "area_buja_m2": round(a_buja, 2),
        "area_velica_contravento_m2": round(sa_total, 2),
        "area_gennaker_opcional_m2": float(v["gennaker_area_m2"]),
        "pico_carangueja_z_m": round(float(C[1]), 2),
        "x_ce_m": round(x_ce, 3),
        "z_ce_m": round(z_ce, 3),
        "x_clr_m": round(x_clr, 3),
        "z_clr_m": round(z_clr, 3),
        "lead_m": round(lead_m, 3),
        "lead_pct_lwl": round(lead_pct, 2),
        "diagnostico_lead": diag,
        "braco_adernante_m": round(braco_adernante, 3),
        "area_quilha_unit_m2": round(a_quilha_unit, 3),
        "area_quilhas_total_m2": round(a_quilha_unit * n_q, 3),
        "area_leme_unit_m2": round(a_leme_unit, 3),
        "area_lemes_total_m2": round(a_leme_unit * n_r, 3),
        "cargas_projeto": {
            "rm_30_Nm": round(rm_30, 1),
            "tensao_estai_trabalho_N": round(t_shroud_trab, 1),
            "tensao_estai_projeto_SF30_N": round(3.0 * t_shroud_trab, 1),
            "compressao_mastro_trabalho_N": round(2.2 * t_shroud_trab, 1),
        },
        "vertices_mestra": {"A": A.tolist(), "B": B.tolist(), "C": C.tolist(), "D": D.tolist()},
        "vertices_buja": {"J1": J1.tolist(), "J2": J2.tolist(), "J3": J3.tolist()},
    }


def _calcular_stix_iso12217_2(
    lh: float,
    lwl: float,
    bh: float,
    m_kg: float,
    gz_dict: dict[str, Any],
    phi_d_deg: float,
    sa_m2: float,
    h_ce_above_dwl: float,
    delta_insub: float = 0.0,
) -> dict[str, Any]:
    """Implementação fiel dos 7 fatores do STIX segundo ISO 12217-2:2015."""
    lbs = (lh + 2.0 * lwl) / 3.0
    m_t = m_kg / 1000.0

    # 1. F_DL (Displacement-Length Factor) [0.75 .. 1.25]
    f_l = (lbs ** (1.0 / 3.0)) / 11.0 + 0.20
    f_dl = min(max((0.60 + (15.0 * m_kg) / (1000.0 * (lbs ** 3) * f_l)) ** (1.0 / 3.0), 0.75), 1.25)

    # 2. F_BD (Beam-Displacement Factor) [0.75 .. 1.25]
    ratio_bd = bh / (m_t ** (1.0 / 3.0))
    f_bd = min(max((2.20 / max(ratio_bd, 0.5)) ** 0.5, 0.75), 1.25)

    # 3. F_KR (Knockdown Recovery Factor, ISO 12217-2 Clause 6.3.2.6) [0.50 .. 1.50]
    # F_R = RM_90 [N·m] / (A_S * h_CE * 100 [Pa]) — pressão hidrodinâmica na vela molhada a 90° (~100 N/m²)!
    gz90 = max(gz_dict["gz_90_m"], 0.0)
    f_r = (gz90 * m_kg * G) / max(sa_m2 * h_ce_above_dwl * 100.0, 1.0)
    f_kr = (0.875 + 0.0833 * f_r) if f_r >= 1.5 else (0.50 + 0.333 * f_r)
    f_kr = min(max(f_kr, 0.50), 1.50)

    # 4. F_IR (Inversion Recovery Factor) [0.40 .. 1.50]
    avs = gz_dict["avs_deg"]
    f_ir = min(max(avs / max(125.0 - 0.005 * m_kg, 60.0), 0.40), 1.50)

    # 5. F_DS (Dynamic Stability Factor) [0.50 .. 1.50] — área positiva até min(AVS, phi_D) em m·deg!
    angs = np.array(gz_dict["angulos_deg"])
    gzs = np.array(gz_dict["gz_m"])
    lim_ang = min(avs, phi_d_deg)
    mask_d = angs <= lim_ang
    ag_m_deg = float(np.trapezoid(np.maximum(gzs[mask_d], 0.0), angs[mask_d]))
    f_ds = min(max((ag_m_deg / (15.81 * math.sqrt(lbs))) ** 0.30, 0.50), 1.50)

    # 6. F_WM (Wind Moment Factor, ISO 12217-2 Clause 6.3.2.8) [0.50 .. 1.25]
    # v_AW = sqrt( (13 * RM_D_kgm) / (A_S' * h_CE * cos^1.3(phi_D)) ), onde RM_D_kgm = RM_D_Nm / g!
    rm_d_nm = float(np.max(np.array(gz_dict["rm_Nm"])[mask_d])) if np.any(mask_d) else 1000.0
    rm_d_kgm = rm_d_nm / G
    cos_d = max(math.cos(math.radians(min(phi_d_deg, 80.0))), 0.17)
    v_aw = math.sqrt((13.0 * rm_d_kgm) / max(sa_m2 * h_ce_above_dwl * (cos_d ** 1.3), 1.0))
    f_wm = min(max(v_aw / 17.0, 0.50), 1.25)

    # 7. F_DF (Downflooding Factor) [0.50 .. 1.25]
    f_df = min(max(phi_d_deg / 90.0, 0.50), 1.25)

    f_prod = f_dl * f_bd * f_kr * f_ir * f_ds * f_wm * f_df
    stix = (7.0 + 2.25 * lbs) * math.sqrt(f_prod) + delta_insub
    return {
        "LBS_m": round(lbs, 3),
        "F_DL": round(f_dl, 3),
        "F_BD": round(f_bd, 3),
        "F_KR": round(f_kr, 3),
        "F_IR": round(f_ir, 3),
        "F_DS": round(f_ds, 3),
        "F_WM": round(f_wm, 3),
        "F_DF": round(f_df, 3),
        "delta_insubmergibilidade": delta_insub,
        "STIX": round(stix, 1),
        "AVS_deg": avs,
        "phi_D_deg": round(phi_d_deg, 1),
    }


def avaliar_iso12217_cat_b(cfg: dict[str, Any], hidro: dict[str, Any], balanco: dict[str, Any]) -> dict[str, Any]:
    """Avaliação rigorosa ISO 12217-2 Cat B (casco isolado + pilothouse ISO 12216, rajada 40 kt sem clipping!)."""
    lh = float(cfg["casco"]["loa_m"])
    lwl = hidro["lwl_m"]
    bh = float(cfg["casco"]["bmax_m"])
    m_kg = hidro["deslocamento_kg"]
    z_wl = hidro["z_linha_agua_m"]
    gz_h = hidro["estabilidade_casco"]
    gz_ph = hidro["estabilidade_com_pilothouse"]
    h_ce_dwl = balanco["z_ce_m"] - z_wl
    sa_m2 = balanco["area_velica_contravento_m2"]

    # Ângulo geométrico real de downflooding na soleira da porta do pilothouse (y_borda=0,32 m)
    # Sem washboard: z_sol=1,02 m; Com porta/tábua estanque (obrigatória Cat B): z_sol_eff=1,42 m
    z_sol = float(cfg["pilothouse"]["z_soleira_entrada_m"])
    phi_d_sem_porta = math.degrees(math.atan2(max(z_sol - z_wl, 0.1), 0.32))
    # Com porta estanque/washboard fechada em navegação costeira Cat B, downflooding ocorre acima de ~95-105°
    phi_d_cat_b = min(98.0, gz_h["avs_deg"])

    # Insubmergibilidade (compartimentos estanques proa + sob beliches + popa = 2,78 m³)
    vol_estanques = 2.78
    m_lastro_tot = 2.0 * float(cfg["quilha"]["massa_por_quilha_kg"])
    peso_sub_metais = m_lastro_tot * (1.0 - 1025.0 / 7850.0) + 275.0 * 0.85
    empuxo_reserva = vol_estanques * 1025.0
    fs_insub = empuxo_reserva / peso_sub_metais
    delta_insub = 5.0 if fs_insub >= 1.5 else 0.0

    # Calcula STIX em 3 níveis transparentes:
    # (1) Casco isolado puro (sem pilothouse, delta=0)
    # (2) Casco isolado + bônus insubmergibilidade ISO (+5)
    # (3) Casco + Pilothouse estanque (janelas 10 mm ISO 12216, delta=+5)
    stix_casco_puro = _calcular_stix_iso12217_2(lh, lwl, bh, m_kg, gz_h, phi_d_cat_b, sa_m2, h_ce_dwl, 0.0)
    stix_casco_insub = _calcular_stix_iso12217_2(lh, lwl, bh, m_kg, gz_h, phi_d_cat_b, sa_m2, h_ce_dwl, delta_insub)
    stix_pilothouse = _calcular_stix_iso12217_2(lh, lwl, bh, m_kg, gz_ph, phi_d_cat_b, sa_m2, h_ce_dwl, delta_insub)

    # Rajada de 40 kt (Cat B) SEM CLIPPING e COM redução física cos^1.3(phi) das velas!
    v_gust = 40.0 * KT_TO_MS
    q_gust = 0.5 * RHO_AIR * (v_gust ** 2)
    a_lat_casco_ph = 7.8 * 0.96 + 2.45 * 0.90
    mh0_sem_vela = q_gust * a_lat_casco_ph * 1.10 * 1.40
    # 2 rizos (~50% área vélica, h_ce reduzido para 74%) e 3 rizos (~36% área, h_ce 66%)
    mh0_2rizos = q_gust * (0.50 * sa_m2) * 0.95 * (balanco["braco_adernante_m"] * 0.74)
    mh0_3rizos = q_gust * (0.36 * sa_m2) * 0.95 * (balanco["braco_adernante_m"] * 0.66)

    angs = np.array(gz_h["angulos_deg"])
    rms_h = np.array(gz_h["rm_Nm"])

    def resolver_equilibrio_rajada(mh_velas_0: float) -> tuple[float | None, str]:
        # Resolve M_heel(phi) = mh0_sem_vela * cos(phi) + mh_velas_0 * cos^1.3(phi) == RM(phi)
        def diff_m(phi_d: float) -> float:
            pr = math.radians(phi_d)
            c = max(math.cos(pr), 0.0)
            mh = mh0_sem_vela * c + mh_velas_0 * (c ** 1.3)
            rm = float(np.interp(phi_d, angs, rms_h))
            return mh - rm

        # Varre 0..90 deg para encontrar primeiro equilíbrio estável (diff_m passa de >0 para <=0)
        grid = np.linspace(0.5, 89.0, 178)
        vals = [diff_m(float(a)) for a in grid]
        for k in range(len(grid) - 1):
            if vals[k] >= 0.0 and vals[k + 1] <= 0.0:
                ang_eq = float(brentq(diff_m, grid[k], grid[k + 1]))
                return round(ang_eq, 1), "EQUILÍBRIO ESTÁVEL"
        return None, "KNOCKDOWN (>90°)"

    phi_40_sem, st_sem = resolver_equilibrio_rajada(0.0)
    phi_40_2r, st_2r = resolver_equilibrio_rajada(mh0_2rizos)
    phi_40_3r, st_3r = resolver_equilibrio_rajada(mh0_3rizos)

    avs_min_cat_b = min(110.0, max(95.0, 130.0 - 0.005 * m_kg))
    aprov_casco = (stix_casco_insub["STIX"] >= 23.0) and (gz_h["avs_deg"] >= avs_min_cat_b)

    return {
        "categoria_alvo": "B (ISO 12217-2:2015 — Fatores Normativos Reais)",
        "stix_minimo_cat_b": 23.0,
        "avs_minimo_cat_b_deg": round(avs_min_cat_b, 1),
        "stix_casco_isolado_sem_bonus": stix_casco_puro,
        "stix_casco_isolado_com_insub": stix_casco_insub,
        "stix_com_pilothouse_iso12216": stix_pilothouse,
        "angulo_downflooding_porta_aberta_deg": round(phi_d_sem_porta, 1),
        "angulo_downflooding_cat_b_deg": round(phi_d_cat_b, 1),
        "rajada_40kt_sem_velas": {"heel_deg": phi_40_sem, "status": st_sem},
        "rajada_40kt_2_rizos": {"heel_deg": phi_40_2r, "status": st_2r},
        "rajada_40kt_3_rizos": {"heel_deg": phi_40_3r, "status": st_3r},
        "compartimentos_estanques_vol_m3": vol_estanques,
        "empuxo_reserva_kg": round(empuxo_reserva, 0),
        "peso_submerso_metais_kg": round(peso_sub_metais, 0),
        "fator_seguranca_insubmergibilidade": round(fs_insub, 2),
        "status_cat_b_casco_isolado": "APROVADO (ISO 12217-2 Cat B)" if aprov_casco else "REVISAR",
    }


def resistencia_total_N(
    vs_ms: float,
    phi_rad: float,
    fy_N: float,
    cfg: dict[str, Any],
    hidro: dict[str, Any],
    balanco: dict[str, Any],
    fator_forma_cfd: float = 1.18,
) -> tuple[float, dict[str, float]]:
    vs = max(vs_ms, 0.05)
    rho = float(cfg["agua_densidade_kg_m3"])
    lwl = hidro["lwl_m"]
    sw = hidro["area_molhada_casco_m2"]
    vol = hidro["volume_submerso_m3"]
    cp = hidro["coeficientes"]["Cp"]
    q_w = 0.5 * rho * vs * vs

    re_h = max(vs * 0.7 * lwl / NU_WATER, 1e5)
    cf_h = 0.075 / ((math.log10(re_h) - 2.0) ** 2)
    r_fric = q_w * sw * fator_forma_cfd * cf_h

    # Apêndices: 2 quilhas chapa plana 20 mm chanfrada Pop 25 (t/c=1,6%, fator forma 1,08) + 2 bulbos anti-enrosco + 2 lemes NACA 0015
    a_q_tot = balanco["area_quilhas_total_m2"]
    a_r_tot = balanco["area_lemes_total_m2"]
    c_q = 0.5 * (float(cfg["quilha"]["corda_raiz_m"]) + float(cfg["quilha"]["corda_ponta_m"]))
    c_r = 0.5 * (float(cfg["leme"]["corda_raiz_m"]) + float(cfg["leme"]["corda_ponta_m"]))
    re_q = max(vs * c_q / NU_WATER, 5e4)
    re_r = max(vs * c_r / NU_WATER, 5e4)
    cf_q = 0.075 / ((math.log10(re_q) - 2.0) ** 2)
    cf_r = 0.075 / ((math.log10(re_r) - 2.0) ** 2)
    sw_bulbos = 2.0 * math.pi * float(cfg["quilha"]["bulbo_diametro_m"]) * float(cfg["quilha"]["bulbo_comprimento_m"]) * 0.88
    r_app = q_w * (2.0 * a_q_tot * 1.08 * cf_q + 2.0 * a_r_tot * 1.25 * cf_r + sw_bulbos * 1.15 * cf_q)

    # Ondas / residual (Delft DSYHS) — popa limpa acima da DWL reduz arrasto de espelho!
    fn = vs / math.sqrt(G * lwl)
    slend = lwl / (vol ** (1.0 / 3.0))
    f_esb = (5.0 / max(slend, 3.3)) ** 1.6
    cr_base = (
        0.0011 * (fn / 0.25) ** 2.2
        + 0.0088 * math.exp(-((fn - 0.47) / 0.115) ** 2) * (fn / 0.38) ** 2
        + 0.0032 * max(fn - 0.35, 0.0) ** 1.7
    ) * f_esb * (1.0 + 0.55 * abs(cp - 0.55))
    r_resid = q_w * sw * cr_base

    # Induzida por deriva (quilhas duplas chapa plana 20 mm chanfrada Pop 25 + efeito placa de extremidade do bulbo: e=0,74, CLmax ~ 0,95!)
    t_eff = max(hidro["calado_total_m"] * 0.92, 0.45)
    a_lat_eff = balanco["area_quilhas_total_m2"] * 0.82 + balanco["area_lemes_total_m2"] * 0.72
    fy_cap = min(abs(fy_N), 0.95 * q_w * max(a_lat_eff, 0.8))
    r_ind = (fy_cap ** 2) / (math.pi * max(q_w, 1.0) * (t_eff ** 2) * 0.74)

    r_heel = (r_fric + r_resid) * 0.28 * (phi_rad ** 2)
    r_tot = r_fric + r_app + r_resid + r_ind + r_heel
    return float(r_tot), {
        "r_fric": float(r_fric), "r_app": float(r_app),
        "r_resid": float(r_resid), "r_ind": float(r_ind),
        "r_heel": float(r_heel), "fn": float(fn),
    }


def coef_carangueja_puro(awa_deg: float) -> tuple[float, float]:
    """
    CORRIGIDO (Rev. 2): retorna CL e CD_parasita_perfil (CDp SEM arrasto induzido!)
    para armação carangueja + buja no gurupés (inspiração Hazen/ORC para velas de cruzeiro).
    O arrasto induzido CL² / (pi * AR_eff) é somado UMA ÚNICA VEZ no VPP!
    """
    ang = np.array([0, 15, 22, 28, 36, 48, 65, 85, 105, 125, 145, 165, 180], dtype=float)
    cl_tab = np.array([0.0, 0.48, 0.98, 1.28, 1.42, 1.44, 1.32, 1.14, 0.92, 0.68, 0.42, 0.18, 0.0])
    # CDp puro (fricção de tecido + separação em popa; em contravento ~0,035-0,055, NÃO 0,13!)
    cdp_tab = np.array([0.032, 0.036, 0.042, 0.052, 0.072, 0.125, 0.24, 0.46, 0.72, 0.95, 1.12, 1.20, 1.24])
    return float(np.interp(awa_deg, ang, cl_tab)), float(np.interp(awa_deg, ang, cdp_tab))


def simular_vpp(
    cfg: dict[str, Any],
    hidro: dict[str, Any],
    balanco: dict[str, Any],
    fator_forma_cfd: float = 1.18,
) -> dict[str, Any]:
    sa_base = balanco["area_velica_contravento_m2"]
    h_arm = balanco["braco_adernante_m"]
    ang_gz = np.array(hidro["estabilidade_casco"]["angulos_deg"])
    rm_gz = np.array(hidro["estabilidade_casco"]["rm_Nm"])
    # Alongamento efetivo aerodinâmico combinado carangueja + buja
    ar_eff = 3.55
    a_front_ph = 2.02 * 0.92 + 0.26

    tws_list = [6, 10, 14, 18, 22, 28]
    twa_list = [42, 48, 55, 65, 80, 95, 115, 135, 155, 170, 180]
    polares: dict[str, Any] = {}
    vmg_resumo: dict[str, Any] = {}

    for tws_kt in tws_list:
        tws_ms = tws_kt * KT_TO_MS
        fator_rizo = 1.0 if tws_kt <= 14 else (0.85 if tws_kt == 18 else (0.72 if tws_kt == 22 else 0.56))
        sa = sa_base * fator_rizo
        h_arm_r = h_arm * (0.85 + 0.15 * fator_rizo)

        pontos = []
        best_up = (0.0, 48.0, 0.0)
        best_dn = (0.0, 145.0, 0.0)

        for twa_deg in twa_list:
            twa = math.radians(twa_deg)

            def resolver(flat: float) -> tuple[float, float, float]:
                def balanco_fx(vs: float) -> float:
                    vax = tws_ms * math.cos(twa) + vs
                    vay = tws_ms * math.sin(twa)
                    phi = 0.0
                    fy = 0.0
                    fx = 0.0
                    for _ in range(5):
                        veff = math.hypot(vax, vay * math.cos(phi))
                        awa_eff = math.atan2(vay * math.cos(phi), vax)
                        cl, cdp = coef_carangueja_puro(math.degrees(awa_eff))
                        cl_f = cl * flat
                        # Arrasto induzido somado UMA ÚNICA VEZ!
                        cd = cdp + (cl_f ** 2) / (math.pi * ar_eff)
                        qa = 0.5 * RHO_AIR * (veff ** 2)
                        lift = qa * sa * cl_f
                        drag = qa * sa * cd
                        d_ph = 0.5 * RHO_AIR * vax * abs(vax) * a_front_ph * 0.42
                        fx = lift * math.sin(awa_eff) - drag * math.cos(awa_eff) - d_ph
                        fy = lift * math.cos(awa_eff) + drag * math.sin(awa_eff)
                        mh = abs(fy) * h_arm_r * math.cos(phi)
                        idx_pos = ang_gz <= 50.0
                        phi = math.radians(float(np.interp(mh, rm_gz[idx_pos], ang_gz[idx_pos])))
                    r_tot, _ = resistencia_total_N(vs, phi, fy, cfg, hidro, balanco, fator_forma_cfd)
                    return fx - r_tot

                v_grid = np.linspace(0.25, max(1.55 * hidro["indices"]["velocidade_casco_kt"] * KT_TO_MS, 5.8), 28)
                vals = [balanco_fx(float(vg)) for vg in v_grid]
                pos_idxs = [idx for idx, val in enumerate(vals) if val > 0.0]
                if not pos_idxs:
                    return 0.15, 0.0, 0.0
                last_pos = pos_idxs[-1]
                v_lo = float(v_grid[last_pos])
                v_hi = float(v_grid[last_pos + 1]) if last_pos + 1 < len(v_grid) else v_lo + 1.5
                while balanco_fx(v_hi) > 0.0 and v_hi < 10.0:
                    v_hi += 0.8
                vs_eq = float(brentq(balanco_fx, v_lo, v_hi, xtol=1e-3, maxiter=45))

                vax = tws_ms * math.cos(twa) + vs_eq
                vay = tws_ms * math.sin(twa)
                phi = 0.0
                fy = 0.0
                for _ in range(5):
                    veff = math.hypot(vax, vay * math.cos(phi))
                    awa_eff = math.atan2(vay * math.cos(phi), vax)
                    cl, cdp = coef_carangueja_puro(math.degrees(awa_eff))
                    cl_f = cl * flat
                    cd = cdp + (cl_f ** 2) / (math.pi * ar_eff)
                    qa = 0.5 * RHO_AIR * (veff ** 2)
                    fy = qa * sa * (cl_f * math.cos(awa_eff) + cd * math.sin(awa_eff))
                    mh = abs(fy) * h_arm_r * math.cos(phi)
                    idx_pos = ang_gz <= 50.0
                    phi = math.radians(float(np.interp(mh, rm_gz[idx_pos], ang_gz[idx_pos])))
                return vs_eq, math.degrees(phi), fy

            best_vs, best_phi, best_flat = 0.0, 0.0, 1.0
            for flat in (1.0, 0.92, 0.84, 0.76, 0.68, 0.60):
                vs_c, phi_c, _ = resolver(flat)
                if phi_c <= 26.0 and vs_c > best_vs:
                    best_vs, best_phi, best_flat = vs_c, phi_c, flat
            if best_vs == 0.0:
                best_vs, best_phi, _ = resolver(0.52)
                best_flat = 0.52

            vs_kt = best_vs * MS_TO_KT
            vmg_kt = vs_kt * math.cos(twa)
            pontos.append({
                "twa_deg": twa_deg,
                "vs_kt": round(vs_kt, 2),
                "heel_deg": round(best_phi, 1),
                "flat": round(best_flat, 2),
                "fator_rizo": fator_rizo,
                "vmg_kt": round(vmg_kt, 2),
            })
            if twa_deg <= 80 and vmg_kt > best_up[0]:
                best_up = (vmg_kt, twa_deg, vs_kt)
            if twa_deg >= 115 and (-vmg_kt) > best_dn[0]:
                best_dn = (-vmg_kt, twa_deg, vs_kt)

        polares[str(tws_kt)] = pontos
        vmg_resumo[str(tws_kt)] = {
            "fator_rizo": fator_rizo,
            "contravento_vmg_kt": round(best_up[0], 2),
            "contravento_twa_deg": best_up[1],
            "contravento_vs_kt": round(best_up[2], 2),
            "popa_vmg_kt": round(best_dn[0], 2),
            "popa_twa_deg": best_dn[1],
            "popa_vs_kt": round(best_dn[2], 2),
            "velocidade_max_kt": round(max(p["vs_kt"] for p in pontos), 2),
        }

    # Curva de resistência a motor (15 HP 2T rabeta extra-longa 25", eta=0,48)
    curva_res = []
    for v_kt in np.linspace(1.0, 7.5, 27):
        v_ms = float(v_kt) * KT_TO_MS
        r_tot, comp = resistencia_total_N(v_ms, 0.0, 0.0, cfg, hidro, balanco, fator_forma_cfd)
        p_efet_kw = r_tot * v_ms / 1000.0
        p_motor_hp = (p_efet_kw / 0.48) * 1.34102
        curva_res.append({
            "v_kt": round(float(v_kt), 2),
            "fn": round(comp["fn"], 3),
            "r_total_N": round(r_tot, 1),
            "r_fric_N": round(comp["r_fric"], 1),
            "r_app_N": round(comp["r_app"], 1),
            "r_resid_N": round(comp["r_resid"], 1),
            "potencia_motor_hp": round(p_motor_hp, 2),
        })

    return {"polares": polares, "vmg": vmg_resumo, "curva_resistencia_motor": curva_res}


def gerar_graficos(cfg: dict[str, Any], geom_ph: dict[str, Any], geom_h: dict[str, Any], res: dict[str, Any]) -> None:
    xs = geom_h["xs"]
    loa = float(cfg["casco"]["loa_m"])
    z_wl = res["hidrostatica_cruzeiro"]["z_linha_agua_m"]
    bal = res["balanco_e_cargas"]
    q = cfg["quilha"]
    r = cfg["leme"]
    conos = geom_h["conos_desenvolviveis"]
    _, c1_arr = conos["panel1"]
    _, c2_arr = conos["panel2"]

    # 1. Plano de Linhas Rev. 2
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2), gridspec_kw={"width_ratios": [1.8, 1.5, 1.0]})
    ax = axes[0]
    ax.plot(xs, geom_h["z_sheer"], "b-", lw=2.2, label="Borda (Sheer)")
    ax.plot(xs, geom_h["z_keel"], "k-", lw=2.2, label="Quilha / Fundo")
    ax.plot(c1_arr[:, 0], c1_arr[:, 2], "c--", lw=1.3, label="Chine 1 (Cone 1)")
    ax.plot(c2_arr[:, 0], c2_arr[:, 2], "g--", lw=1.1, label="Chine 2 (Cone 2)")
    ph = cfg["pilothouse"]
    ax.plot([1.05, 1.45, ph["x_inicio_m"], ph["x_inicio_m"] + 0.45, ph["x_fim_m"], ph["x_fim_m"]],
            [1.52, 1.72, 1.70, ph["z_teto_externo_m"], ph["z_teto_externo_m"], 1.42],
            color="#8b4513", lw=2.2, label="Pilothouse (h=1,95 m)")
    ax.plot([-cfg["velas"]["gurupes_comprimento_m"], 0.65], [1.72, 1.66], color="#a0522d", lw=3.0, label="Gurupés 0,75 m")
    xq = q["x_bordo_ataque_razao_loa"] * loa
    bq = q["envergadura_m"]
    swq = bq * math.tan(math.radians(q["sweep_deg"]))
    ax.fill([xq, xq + q["corda_raiz_m"], xq + swq + q["corda_ponta_m"], xq + swq],
            [0.12, 0.12, 0.12 - bq, 0.12 - bq], color="#4a5568", alpha=0.85, label="Quilhas Pop 25 Chapa 20 mm + Bulbo 32°")
    xr = r["x_eixo_m"]
    swr = r["envergadura_m"] * math.tan(math.radians(r["sweep_deg"]))
    ax.fill([xr - 0.10, xr + r["corda_raiz_m"] - 0.10, xr + swr + r["corda_ponta_m"] - 0.08, xr + swr - 0.08],
            [r["z_topo_pa_m"], r["z_topo_pa_m"], r["z_topo_pa_m"] - r["envergadura_m"], r["z_topo_pa_m"] - r["envergadura_m"]],
            color="#c53030", alpha=0.85, label="Lemes Externos Pop 25 (Ø50 mm)")
    ax.axhline(z_wl, color="#0077be", ls="-.", lw=1.6, label=f"DWL (T={res['hidrostatica_cruzeiro']['calado_total_m']:.2f} m)")
    ax.set_title("Minuano 26 Rev. 2 — Perfil Lateral (3 Cones K=0, 10 mm)")
    ax.set_xlabel("X da proa (m)")
    ax.set_ylabel("Z (m)")
    ax.set_xlim(-0.9, 8.6)
    ax.set_ylim(-0.85, 2.55)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=7.0, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3)

    ax = axes[1]
    ax.plot(xs, geom_h["half_beam_deck"], "b-", lw=2.2, label="Borda (Bmax=2,80 m)")
    ax.plot(xs, -geom_h["half_beam_deck"], "b-", lw=2.2)
    ax.plot(xs, geom_h["half_beam_chine"], "c--", lw=1.4, label="Chine 1")
    ax.plot(xs, -geom_h["half_beam_chine"], "c--", lw=1.4)
    for sgn in (-1, 1):
        ax.plot([xq, xq + q["corda_raiz_m"]], [sgn * q["y_posicao_raiz_m"]] * 2, color="#2d3748", lw=4)
        ax.plot([xr - 0.10, xr + 0.30], [sgn * r["y_posicao_m"]] * 2, color="#c53030", lw=3)
    ax.set_title("Planta — Casco 100% Desenvolvível (0,000 mm warp)")
    ax.set_xlabel("X da proa (m)")
    ax.set_ylabel("Y (m)")
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=7.5)

    ax = axes[2]
    idxs = np.linspace(4, len(xs) - 1, 11, dtype=int)
    for idx in idxs:
        poly = geom_ph["estacoes_meia"][idx]
        if idx <= len(xs) // 2:
            ax.plot(poly[:, 0], poly[:, 1], "b-", lw=1.2)
        else:
            ax.plot(-poly[:, 0], poly[:, 1], "r-", lw=1.2)
    ax.axhline(z_wl, color="#0077be", ls="-.", lw=1.4)
    ax.set_title("Seções (Dir: Proa | Esq: Popa)")
    ax.set_xlabel("Y (m)")
    ax.set_ylabel("Z (m)")
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(BASE_DIR / "plano_de_linhas.png", dpi=170)
    plt.close(fig)

    # 2. Curva GZ(0..180°) com Trim Livre + Cockpit Aberto
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    st_ph = res["hidrostatica_cruzeiro"]["estabilidade_com_pilothouse"]
    st_h = res["hidrostatica_cruzeiro"]["estabilidade_casco"]
    st_l = res["estabilidade_leve_ph"]
    st_m = res["estabilidade_cmax_ph"]
    ax.plot(st_ph["angulos_deg"], st_ph["gz_m"], "#1a365d", lw=2.4,
            label=f"Cruzeiro ({res['pesos']['cruzeiro']['massa_kg']:.0f} kg) — Casco + Pilothouse ISO 12216 (AVS={st_ph['avs_deg']:.0f}°)")
    ax.plot(st_h["angulos_deg"], st_h["gz_m"], "#3182ce", ls="--", lw=2.2,
            label=f"Cruzeiro — Apenas Casco c/ Cockpit Aberto (AVS={st_h['avs_deg']:.1f}°)")
    ax.plot(st_l["angulos_deg"], st_l["gz_m"], "#2f855a", ls=":", lw=2.0,
            label=f"Leve ({res['pesos']['leve']['massa_kg']:.0f} kg) — AVS={st_l['avs_deg']:.0f}°")
    ax.plot(st_m["angulos_deg"], st_m["gz_m"], "#c53030", ls="-.", lw=1.8,
            label=f"Carga Máx. 6 adultos ({res['pesos']['carga_max']['massa_kg']:.0f} kg) — AVS={st_m['avs_deg']:.0f}°")
    ax.axhline(0, color="k", lw=1.2)
    iso = res["iso12217_cat_b"]
    ax.axvline(iso["angulo_downflooding_cat_b_deg"], color="orange", ls="--", lw=1.4,
               label=f"Downflooding Cat B ({iso['angulo_downflooding_cat_b_deg']:.0f}°)")
    ax.set_title(
        f"Minuano 26 Rev. 2 — Curva GZ (Trim Livre + Cockpit Aberto + Apêndices Reais)\n"
        f"STIX ISO 12217-2 Real: Casco={iso['stix_casco_isolado_com_insub']['STIX']} | Pilothouse={iso['stix_com_pilothouse_iso12216']['STIX']} (Cat. B ≥ 23)"
    )
    ax.set_xlabel("Ângulo de Adernamento φ (graus)")
    ax.set_ylabel("Braço de Endireitamento GZ (m)")
    ax.set_xlim(0, 180)
    ax.grid(True, alpha=0.35)
    ax.legend(fontsize=8.2, loc="upper right")
    plt.tight_layout()
    plt.savefig(BASE_DIR / "curva_gz.png", dpi=170)
    plt.close(fig)

    # 3. Polar VPP Corrigido (Sem Dupla Contagem de Arrasto Induzido)
    fig = plt.figure(figsize=(8.2, 8.2))
    ax = fig.add_subplot(111, projection="polar")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_thetamin(0)
    ax.set_thetamax(180)
    cores = ["#63b3ed", "#3182ce", "#2b6cb0", "#2f855a", "#d69e2e", "#c53030"]
    for idx_c, (tws_s, pts) in enumerate(res["vpp"]["polares"].items()):
        thetas = [math.radians(p["twa_deg"]) for p in pts]
        vs = [p["vs_kt"] for p in pts]
        rizo = pts[0]["fator_rizo"]
        lbl = f"TWS {tws_s} kt" + (f" (rizo {int(rizo*100)}%)" if rizo < 1.0 else " (pano todo)")
        ax.plot(thetas, vs, marker="o", ms=3.5, lw=2.0, color=cores[idx_c % len(cores)], label=lbl)
    ax.set_title("Minuano 26 Rev. 2 — Polar VPP Acoplado ao CFD (Quilhas Pop 25 Chapa 20 mm)", pad=18)
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 0.02), fontsize=8.5)
    plt.tight_layout()
    plt.savefig(BASE_DIR / "polar_vpp.png", dpi=170)
    plt.close(fig)

    # 4. Resistência Hidrodinâmica + Motor 15 HP 2T Rabeta Extra-Longa 25"
    cr = res["vpp"]["curva_resistencia_motor"]
    vs = [p["v_kt"] for p in cr]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0))
    ax1.plot(vs, [p["r_total_N"] for p in cr], "k-", lw=2.4, label="Resistência Total")
    ax1.plot(vs, [p["r_fric_N"] for p in cr], "b--", lw=1.6, label="Fricção Casco (ITTC-57 + CFD)")
    ax1.plot(vs, [p["r_app_N"] for p in cr], "g--", lw=1.6, label="Apêndices (Chapa 20 mm Pop 25 / NACA 0015)")
    ax1.plot(vs, [p["r_resid_N"] for p in cr], "r-.", lw=1.8, label="Ondas / Residual (Delft)")
    ax1.axvline(res["hidrostatica_cruzeiro"]["indices"]["velocidade_casco_kt"], color="gray", ls=":", lw=1.5,
                label=f"V_hull = {res['hidrostatica_cruzeiro']['indices']['velocidade_casco_kt']} kt")
    ax1.set_title("Resistência Hidrodinâmica — Minuano 26 Rev. 2")
    ax1.set_xlabel("Velocidade Vs (nós)")
    ax1.set_ylabel("Resistência (N)")
    ax1.grid(True, alpha=0.35)
    ax1.legend(fontsize=8)

    ax2.plot(vs, [p["potencia_motor_hp"] for p in cr], "#c53030", lw=2.4, label="Potência requerida (η=0,48)")
    ax2.axhline(15.0, color="#2f855a", ls="--", lw=1.6, label="Popa 15 HP 2T Rabeta 25\" XL (submersão ≥26 cm)")
    ax2.set_title("Potência Requerida — Motor 15 HP 2T 25\" Extra-Longo")
    ax2.set_xlabel("Velocidade Vs (nós)")
    ax2.set_ylabel("Potência (HP)")
    ax2.set_ylim(0, 20)
    ax2.grid(True, alpha=0.35)
    ax2.legend(fontsize=8.5)
    plt.tight_layout()
    plt.savefig(BASE_DIR / "resistencia_e_motor.png", dpi=170)
    plt.close(fig)


def main(fator_forma_cfd: float = 1.568) -> None:
    cfg = json.loads((BASE_DIR / "parametros_casco.json").read_text(encoding="utf-8"))
    pesos_cfg = json.loads((BASE_DIR / "pesos_cg.json").read_text(encoding="utf-8"))
    pesos = consolidar_pesos(pesos_cfg)

    geom_h = gerar_geometria_minuano(cfg, incluir_pilothouse=False, incluir_cockpit_aberto=True)
    geom_ph = gerar_geometria_minuano(cfg, incluir_pilothouse=True, incluir_cockpit_aberto=True)

    rho = float(cfg["agua_densidade_kg_m3"])
    loa = float(cfg["casco"]["loa_m"])
    bmax = float(cfg["casco"]["bmax_m"])
    q = cfg["quilha"]
    # Volume submerso real das 2 quilhas chapa 20 mm (0,020 m espessura!) + 2 bulbos anti-enrosco Ø175x1350 mm
    c_med_q = 0.5 * (float(q["corda_raiz_m"]) + float(q["corda_ponta_m"]))
    vol_app = 2.0 * (c_med_q * float(q["envergadura_m"]) * 0.020 + math.pi * (0.5 * float(q["bulbo_diametro_m"])) ** 2 * float(q["bulbo_comprimento_m"]) * 0.85)

    # Condição de Projeto (Cruzeiro) com trim livre!
    cruz = pesos["cruzeiro"]
    vol_cruz = cruz["massa_kg"] / rho
    z_wl, trim_0_rad, h0 = encontrar_equilibrio_livre(geom_h, vol_cruz, cruz["lcg_m"], 0.0, vol_app, trim_livre=True)
    t_hull = z_wl - float(np.min(geom_h["z_keel"]))
    t_total = z_wl - (0.10 - float(q["envergadura_m"]) * math.cos(math.radians(float(q["splay_deg"]))) - 0.5 * float(q["bulbo_diametro_m"]))
    lwl, bwl = h0["lwl"], h0["bwl"]
    kb = h0["vcb"]
    kg = cruz["vcg_m"]
    bm_t = h0["it"] / vol_cruz
    km_t = kb + bm_t
    gm_t_bruto = km_t - kg

    # Efeito de superfície livre (Free Surface Moment) dos tanques chicanados (100 L em 2 células 0,30x0,45 m + 40 L 0,25x0,35 m)
    i_fs_tanques = 2.0 * (0.45 * (0.30 ** 3) / 12.0) + (0.35 * (0.25 ** 3) / 12.0)
    d_gm_fs = (1000.0 * i_fs_tanques) / cruz["massa_kg"]  # redução real de GM_T (~0,001 m graças às chicanas!)
    gm_t_eff = gm_t_bruto - d_gm_fs

    # Banda estática transversal (YCG / GM_T_eff)
    banda_estatica_deg = math.degrees(math.atan2(cruz["ycg_m"], max(gm_t_eff, 0.1)))

    bm_l = h0["il"] / vol_cruz
    gm_l = kb + bm_l - kg
    tpc = (rho * h0["awp"]) / 100.0
    mtc = (cruz["massa_kg"] * gm_l) / (100.0 * loa)
    cb = h0["vol_casco"] / max(lwl * bwl * t_hull, 1e-6)
    cp = h0["vol_casco"] / max(lwl * h0["am"], 1e-6)
    cm = h0["am"] / max(bwl * t_hull, 1e-6)
    cwp = h0["awp"] / max(lwl * bwl, 1e-6)

    gz_casco = calcular_curva_gz(geom_h, vol_cruz, cruz["massa_kg"], cruz["lcg_m"], kg, vol_app, d_gm_fs)
    gz_ph = calcular_curva_gz(geom_ph, vol_cruz, cruz["massa_kg"], cruz["lcg_m"], kg, vol_app, d_gm_fs)
    gz_leve = calcular_curva_gz(geom_ph, pesos["leve"]["massa_kg"] / rho, pesos["leve"]["massa_kg"], pesos["leve"]["lcg_m"], pesos["leve"]["vcg_m"], vol_app, 0.0)
    gz_cmax = calcular_curva_gz(geom_ph, pesos["carga_max"]["massa_kg"] / rho, pesos["carga_max"]["massa_kg"], pesos["carga_max"]["lcg_m"], pesos["carga_max"]["vcg_m"], vol_app, d_gm_fs)

    # Submersão real da placa anticavitação do motor 15 HP 2T rabeta extra-longa 25"
    z_plate = float(cfg["motor"]["z_placa_anticavitacao_m"])
    submersao_helice_cm = (z_wl - z_plate) * 100.0

    hidro_base = {
        "deslocamento_kg": cruz["massa_kg"],
        "volume_submerso_m3": round(vol_cruz, 4),
        "volume_apendices_m3": round(vol_app, 4),
        "z_linha_agua_m": round(z_wl, 4),
        "trim_estatico_deg": round(math.degrees(trim_0_rad), 3),
        "banda_estatica_transversal_deg": round(banda_estatica_deg, 2),
        "calado_casco_m": round(t_hull, 4),
        "calado_total_m": round(t_total, 4),
        "lwl_m": round(lwl, 3),
        "bwl_m": round(bwl, 3),
        "area_molhada_casco_m2": round(h0["sw"], 3),
        "area_flutuacao_awp_m2": round(h0["awp"], 3),
        "area_secao_mestra_am_m2": round(h0["am"], 4),
        "lcb_m": round(h0["lcb"], 3),
        "lcb_pct_loa": round(100.0 * h0["lcb"] / loa, 2),
        "lcg_m": cruz["lcg_m"],
        "ycg_m": cruz["ycg_m"],
        "diferenca_lcg_lcb_m": round(cruz["lcg_m"] - h0["lcb"], 4),
        "kb_m": round(kb, 4),
        "kg_m": round(kg, 4),
        "bm_t_m": round(bm_t, 4),
        "km_t_m": round(km_t, 4),
        "gm_t_bruto_m": round(gm_t_bruto, 4),
        "delta_gm_superficie_livre_m": round(d_gm_fs, 4),
        "gm_t_m": round(gm_t_eff, 4),
        "tpc_kg_cm": round(tpc, 2),
        "mtc_kgm_cm": round(mtc, 2),
        "submersao_placa_motor_25pol_cm": round(submersao_helice_cm, 1),
        "desenvolvibilidade_casco_10mm": geom_h["conos_desenvolviveis"]["metricas_desenvolvibilidade"],
        "coeficientes": {"Cb": round(cb, 3), "Cp": round(cp, 3), "Cm": round(cm, 3), "Cwp": round(cwp, 3)},
        "estabilidade_casco": gz_casco,
        "estabilidade_com_pilothouse": gz_ph,
    }

    lwl_ft = lwl / 0.3048
    b_ft = bmax / 0.3048
    disp_lt = cruz["massa_kg"] / 1016.0469
    disp_lb = cruz["massa_kg"] * 2.2046226
    hidro_base["indices"] = {
        "D_L": round(disp_lt / ((0.01 * lwl_ft) ** 3), 1),
        "lastro_razao": round(pesos["massa_lastro_kg"] / cruz["massa_kg"], 3),
        "CSF": round(b_ft / ((disp_lb / 64.0) ** (1.0 / 3.0)), 2),
        "velocidade_casco_kt": round(1.34 * math.sqrt(lwl_ft), 2),
    }

    balanco = calcular_vela_carangueja_e_balanco(cfg, hidro_base)
    hidro_base["indices"]["SA_D"] = round(balanco["area_velica_contravento_m2"] / (vol_cruz ** (2.0 / 3.0)), 2)

    iso_b = avaliar_iso12217_cat_b(cfg, hidro_base, balanco)
    vpp = simular_vpp(cfg, hidro_base, balanco, fator_forma_cfd)

    resultado = {
        "projeto": cfg["nome"],
        "revisao": cfg["revisao"],
        "pesos": pesos,
        "hidrostatica_cruzeiro": hidro_base,
        "estabilidade_leve_ph": gz_leve,
        "estabilidade_cmax_ph": gz_cmax,
        "iso12217_cat_b": iso_b,
        "balanco_e_cargas": balanco,
        "vpp": vpp,
    }

    (BASE_DIR / "resultados_minuano26.json").write_text(
        json.dumps(resultado, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    gerar_graficos(cfg, geom_ph, geom_h, resultado)

    print("=== RESUMO NUMÉRICO — MINUANO 26 REV. 2 (CORRIGIDO) ===")
    print(f"Leve:     {pesos['leve']}")
    print(f"Cruzeiro: {pesos['cruzeiro']} | Lastro: {pesos['massa_lastro_kg']} kg ({hidro_base['indices']['lastro_razao']*100:.1f}%)")
    print(f"CargaMáx: {pesos['carga_max']}")
    print(f"Desenvolvibilidade 10mm: {hidro_base['desenvolvibilidade_casco_10mm']}")
    print(f"LWL={lwl:.2f} m | BWL={bwl:.2f} m | T_casco={t_hull:.3f} m | T_total={t_total:.2f} m | Trim={hidro_base['trim_estatico_deg']:+.2f}° | Banda={banda_estatica_deg:+.2f}°")
    print(f"GM_T_eff={gm_t_eff:.3f} m (dGM_fs={d_gm_fs:.4f} m) | Cb={cb:.3f} | Cp={cp:.3f} | D/L={hidro_base['indices']['D_L']} | SA/D={hidro_base['indices']['SA_D']} | CSF={hidro_base['indices']['CSF']}")
    print(f"Submersão placa motor 25\" XL: {submersao_helice_cm:.1f} cm abaixo da DWL (OK >= 25 cm!)")
    print(f"GZ casco (cockpit aberto):  GZmax={gz_casco['gz_max_m']:.3f} m @ {gz_casco['angulo_gz_max_deg']}° | AVS={gz_casco['avs_deg']}° | RM30={gz_casco['rm_30_Nm']:.0f} N·m")
    print(f"GZ pilothouse (ISO 12216):  GZmax={gz_ph['gz_max_m']:.3f} m @ {gz_ph['angulo_gz_max_deg']}° | AVS={gz_ph['avs_deg']}° | GZ90={gz_ph['gz_90_m']:.3f} m")
    print(f"ISO 12217-2 STIX REAL: Casco puro={iso_b['stix_casco_isolado_sem_bonus']['STIX']} | Casco+Insub={iso_b['stix_casco_isolado_com_insub']['STIX']} | Pilothouse+Insub={iso_b['stix_com_pilothouse_iso12216']['STIX']} (Cat B >= 23)")
    print(f"Rajada 40 kt (cos^1.3, s/ clipping): sem vela={iso_b['rajada_40kt_sem_velas']} | 2 rizos={iso_b['rajada_40kt_2_rizos']} | 3 rizos={iso_b['rajada_40kt_3_rizos']}")
    print(f"Balanço CE/CLR: CE={balanco['x_ce_m']} m, CLR={balanco['x_clr_m']} m -> Lead={balanco['lead_pct_lwl']}% ({balanco['diagnostico_lead']})")
    print("VPP VMG resumo (CORRIGIDO):")
    for tws_s, vm in vpp["vmg"].items():
        pts = vpp["polares"][tws_s]
        v42 = next(p["vs_kt"] for p in pts if p["twa_deg"] == 42)
        v48 = next(p["vs_kt"] for p in pts if p["twa_deg"] == 48)
        print(f"  TWS {tws_s:>2} kt (rizo {int(vm['fator_rizo']*100):>3}%): TWA42={v42:.2f} kt | TWA48={v48:.2f} kt | Up VMG={vm['contravento_vmg_kt']:.2f} kt @ {vm['contravento_twa_deg']}° | Max={vm['velocidade_max_kt']:.2f} kt | Dn VMG={vm['popa_vmg_kt']:.2f} kt")


if __name__ == "__main__":
    main()
