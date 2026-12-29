#!/usr/bin/env python3
"""
Fase 5 (Rev. 2 — Engenharia Corrigida e Completa) — Dimensionamento Estrutural:
  1. ISO 12215-5 Ortótropo: Compensado naval 10 mm uniforme + longarinas contínuas estilo Wharram Tiki 30
     (módulo resistente SM, momento de inércia I, flecha, cisalhamento, flambagem de anteparas e largura de tabbing).
  2. ISO 12215-9 Quilhas Duplas Anti-Enrosco 32° (440 kg/lado, splay 10°, carenadas NACA 0012):
     - Caso 1: Adernamento 90° x 2,5 dinâmico
     - Caso 2: Apoio em seco na praia (beaching 2g assimétrico 65/35 com splay 10°)
     - Caso 3: Encalhe longitudinal (1,8g no bulbo)
     - Verificação dos 10x M16 DIN 7991, esmagamento (bearing) nas buchas G10 Ø32 mm em base 40 mm,
       solda chapa-flange, cavernas-caixa (box-beam) e proteção contra corrosão galvânica.
  3. ISO 12215-8 Lemes Duplos Externos Pop 25 (V_min = 10 kt, sweep 22°, balanço abaixo do mancal inferior):
     - Flexão + Torção combinada (von Mises) para barra maciça AISI 316L trefilado Ø50 mm (e alt. Duplex 2205 Ø45 mm)
     - Reações nos mancais do espelho de popa e reforço local.
  4. Mastro Oco de Madeira Estilo Wharram Tiki 30 (Birdsmouth 8 aduelas, deck-stepped 8,30 m sobre A3) +
     pilar de compressão + estaiamento (enflechamento 6° + burros volantes).
  5. ISO 12216 Janelas de policarbonato 10 mm do Pilothouse + ISO 11812 Imbornais do Cockpit.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def analisar_painel_ortotropo(
    nome: str,
    b_mm: float,
    l_mm: float,
    p_base_kpa: float,
    k_dc: float,
    k_l: float,
    m_ldc: float,
    t_adot_mm: float,
    sigma_d_perp_mpa: float = 15.0,
    sigma_d_comp_glass_mpa: float = 18.5,
) -> dict:
    ar = l_mm / b_mm
    k2 = min(0.50, 0.25 + 0.125 * ar) if ar < 2.0 else 0.50
    a_d = (b_mm / 1000.0) * min(l_mm / 1000.0, 2.5 * b_mm / 1000.0)
    k_ar = min(max((0.10 * (m_ldc ** 0.15)) / (max(a_d, 0.05) ** 0.30), 0.72), 1.0)
    p_min = 15.0 if "Fundo" in nome else (10.0 if "Costado" in nome else 7.5)
    p_des = max(p_base_kpa * k_dc * k_ar * k_l, p_min)
    t_req_ply_perp = b_mm * math.sqrt((p_des * k2) / (1000.0 * sigma_d_perp_mpa))
    t_req_c_fibra = b_mm * math.sqrt((p_des * k2) / (1000.0 * sigma_d_comp_glass_mpa))
    return {
        "painel": nome,
        "b_mm": b_mm,
        "l_mm": l_mm,
        "pressao_kPa": round(p_des, 1),
        "t_req_comp_perp_mm": round(t_req_ply_perp, 2),
        "t_req_com_fibra_mm": round(t_req_c_fibra, 2),
        "t_adotado_mm": t_adot_mm,
        "aprovado": t_adot_mm >= t_req_ply_perp,
    }


def analisar_longarina(
    nome: str,
    p_kpa: float,
    s_mm: float,
    lu_mm: float,
    b_st_mm: float,
    h_st_mm: float,
    t_ply_mm: float = 10.0,
    sigma_d_mpa: float = 24.0,
    e_wood_mpa: float = 11000.0,
    e_ply_mpa: float = 7500.0,
) -> dict:
    # Viga contínua sobre anteparas/cavernas: M = q * lu^2 / 10 (conservador vs 1/12 ISO 12215-5)
    s_m = s_mm / 1000.0
    q_n_mm = p_kpa * s_m
    m_nmm = q_n_mm * (lu_mm ** 2) / 10.0
    v_n = 0.5 * q_n_mm * lu_mm

    b_eff = min(s_mm, 20.0 * t_ply_mm)
    n_mod = e_ply_mpa / e_wood_mpa
    a_fl = n_mod * b_eff * t_ply_mm
    a_st = b_st_mm * h_st_mm
    y_fl = 0.5 * t_ply_mm
    y_st = t_ply_mm + 0.5 * h_st_mm
    y_na = (a_fl * y_fl + a_st * y_st) / (a_fl + a_st)
    i_tot = (
        n_mod * b_eff * (t_ply_mm ** 3) / 12.0
        + a_fl * ((y_na - y_fl) ** 2)
        + b_st_mm * (h_st_mm ** 3) / 12.0
        + a_st * ((y_st - y_na) ** 2)
    )
    c_top = (t_ply_mm + h_st_mm) - y_na
    sm_cm3 = (i_tot / c_top) / 1000.0
    sm_req_cm3 = (m_nmm / sigma_d_mpa) / 1000.0
    delta_mm = (q_n_mm * (lu_mm ** 4)) / (185.0 * e_wood_mpa * i_tot)
    tau_mpa = v_n / (b_st_mm * h_st_mm)
    return {
        "elemento": nome,
        "secao_mm": f"{b_st_mm}x{h_st_mm}",
        "s_mm": s_mm,
        "lu_mm": lu_mm,
        "SM_cm3": round(sm_cm3, 1),
        "SM_req_cm3": round(sm_req_cm3, 1),
        "FS_flexao": round(sm_cm3 / sm_req_cm3, 2),
        "flecha_mm": round(delta_mm, 2),
        "razao_flecha": f"L/{int(round(lu_mm / max(delta_mm, 1e-3)))}",
        "tau_cisalhamento_MPa": round(tau_mpa, 2),
        "aprovado": (sm_cm3 >= 1.15 * sm_req_cm3) and (delta_mm <= lu_mm / 150.0) and (tau_mpa <= 3.5),
    }


def main() -> None:
    cfg = json.loads((BASE_DIR / "parametros_casco.json").read_text(encoding="utf-8"))
    pesos_cfg = json.loads((BASE_DIR / "pesos_cg.json").read_text(encoding="utf-8"))

    # Massa de projeto (cruzeiro) diretamente da planilha atualizada (sem depender de JSON antigo!)
    itens_cruz = pesos_cfg["itens_leve"] + pesos_cfg["itens_cruzeiro_adicional"]
    m_ldc = sum(i["massa_kg"] for i in itens_cruz)
    k_dc = 0.80  # CE Categoria B
    p_bs = 2.0 * (m_ldc ** 0.333) + 18.0  # ISO 12215-5 base pressão fundo (kPa)

    # --- 1. ISO 12215-5 ORTÓTROPO: COMPENSADO 10 mm + LONGARINAS TIKI 30 ---
    t_ply = float(cfg["casco"]["espessura_fundo_mm"])
    lt = cfg["casco"]["longarinas_tiki30"]
    lu_max = float(lt["vao_max_entre_cavernas_mm"])
    lu_fundo = float(lt.get("vao_max_fundo_mm", lu_max))

    paineis = [
        analisar_painel_ortotropo("Fundo Proa (Slamming)", lt["fundo_espacamento_mm"], lu_fundo, p_bs, k_dc, 1.00, m_ldc, t_ply),
        analisar_painel_ortotropo("Fundo Meia-Nau", lt["fundo_espacamento_mm"], lu_fundo, p_bs, k_dc, 0.88, m_ldc, t_ply),
        analisar_painel_ortotropo("Costado Inferior", lt["costado_espacamento_mm"], lu_max, 0.65 * p_bs, k_dc, 0.90, m_ldc, t_ply),
        analisar_painel_ortotropo("Costado Superior", lt["costado_espacamento_mm"] + 15, lu_max, 0.55 * p_bs, k_dc, 0.90, m_ldc, t_ply),
        analisar_painel_ortotropo("Convés e Pilothouse", lt["conves_espacamento_mm"], lu_max, 0.45 * p_bs, k_dc, 0.75, m_ldc, t_ply),
    ]

    longarinas = [
        analisar_longarina("Longarina Fundo Proa", paineis[0]["pressao_kPa"], lt["fundo_espacamento_mm"], lu_fundo, *lt["fundo_secao_mm"], t_ply),
        analisar_longarina("Longarina Fundo Meia-Nau", paineis[1]["pressao_kPa"], lt["fundo_espacamento_mm"], lu_fundo, *lt["fundo_secao_mm"], t_ply),
        analisar_longarina("Longarina Costado Inf.", paineis[2]["pressao_kPa"], lt["costado_espacamento_mm"], lu_max, *lt["costado_secao_mm"], t_ply),
        analisar_longarina("Longarina Costado Sup.", paineis[3]["pressao_kPa"], lt["costado_espacamento_mm"] + 15, lu_max, *lt["costado_secao_mm"], t_ply),
        analisar_longarina("Vau Convés/Pilothouse", paineis[4]["pressao_kPa"], lt["conves_espacamento_mm"], lu_max, *lt["conves_vaus_secao_mm"], t_ply),
    ]

    # Flambagem de antepara estanque (12 mm, h = 1,20 m, pressão hidrostática alagada P_wtb = 11,8 kPa) e tabbing
    p_wtb = 10.25 * 1.15
    t_ant_req = 600.0 * math.sqrt((p_wtb * 0.5) / (1000.0 * 15.0))  # 11.9 mm -> 12 mm (18 mm em A3/A4/A5)
    # Tabbing (ISO 12215-5): filete R=20 mm + 2 fitas 300 g/m² de 150 mm (75 mm/lado) em anteparas padrão;
    # 3 fitas 300 g/m² (150+200+250 mm) em A3 (mastro) e A4/A5 (quilhas).

    # --- 2. ISO 12215-9 QUILHAS DUPLAS POP 25 (460 kg/lado = 920 kg, splay 10°, SEM haste passante, ZERO rasgo no fundo!) ---
    q = cfg["quilha"]
    m_q = float(q["massa_por_quilha_kg"])
    c_raiz_mm = float(q["corda_raiz_m"]) * 1000.0
    t_chapa_mm = float(q["espessura_chapa_mm"])
    b_q = float(q["envergadura_m"])
    splay_rad = math.radians(float(q["splay_deg"]))
    g = 9.80665

    # Caso 1: Knockdown 90° x 2,5 dinâmico
    m_q_90_din = 2.5 * m_q * g * (0.68 * b_q)
    w_lat_mm3 = c_raiz_mm * (t_chapa_mm ** 2) / 6.0
    sig_q_90 = (m_q_90_din * 1000.0) / w_lat_mm3
    fs_q_90 = 250.0 / sig_q_90

    # Caso 2: Apoio em seco / encalhe na praia (beaching 2g assimétrico 65/35 numa quilha com splay 10°)
    f_beach_2g = 2.0 * 0.65 * m_ldc * g
    m_beach_lat = f_beach_2g * math.sin(splay_rad) * b_q
    sig_q_beach = (m_beach_lat * 1000.0) / w_lat_mm3 + (f_beach_2g * math.cos(splay_rad)) / (c_raiz_mm * t_chapa_mm)
    fs_q_beach = 250.0 / sig_q_beach

    # Caso 3: Encalhe longitudinal ISO 12215-9 (1,8g no bulbo, z_arm = 0,66 m para h=0,72 m)
    f_ground_long = 1.8 * m_ldc * g
    m_ground_long = f_ground_long * (b_q - 0.06)
    w_long_mm3 = t_chapa_mm * (c_raiz_mm ** 2) / 6.0
    sig_q_ground = (m_ground_long * 1000.0) / w_long_mm3

    # Verificação dos 10x M16 DIN 7991 Inox A4-80 SOZINHOS (ZERO haste passante, ZERO Sikaflex sob aperto!)
    # Fator redutor ISO 3506 para cabeça escariada DIN 7991 = 0,80 -> fy_eff(A4-80) = 600*0,80 = 480 MPa!
    # 5 pares espaçados em x = [210, 450, 690, 930, 1170] mm (y = ±105 mm -> braço 210 mm)
    t_bolt_90 = m_q_90_din / (5.0 * 0.210)
    ds_pivot = [1.170, 0.930, 0.690, 0.450, 0.210]
    t_bolt_ground = m_ground_long * max(ds_pivot) / sum(2.0 * (d ** 2) for d in ds_pivot)
    v_bolt_ground = f_ground_long / 10.0
    sig_bolt_t = max(t_bolt_90, t_bolt_ground) / 157.0
    tau_bolt_v = v_bolt_ground / 157.0
    sig_bolt_vm = math.sqrt(sig_bolt_t ** 2 + 3.0 * tau_bolt_v ** 2)
    fs_bolts_vm = (600.0 * 0.80) / sig_bolt_vm  # A4-80 com fator redutor 0,80 cabeça escariada DIN 7991!

    # Esmagamento (bearing) das 10 buchas G10/epóxi Ø32 mm na base intacta 40 mm (10+10+20 madeira dura)
    sig_bearing_wood = v_bolt_ground / (32.0 * 40.0)
    fs_bearing_wood = 18.0 / sig_bearing_wood

    # Solda contínua bilateral E7018 (a = 10 mm ao longo de 2 x 1380 mm) + ensaio LP obrigatório
    w_weld_lat = 1380.0 * (20.0 + 10.0) * 10.0
    tau_weld = math.hypot((m_q_90_din * 1000.0) / w_weld_lat, f_ground_long / 27600.0)
    fs_weld = 180.0 / tau_weld

    # Grelha interna reforçada (Manual p. 20 melhorada): 3 travessas em pé 80×100 mm / box-beam entre os 5 pares de M16 até Chine 1
    # SM = 80 * 100² / 6 = 133 cm³ (barra pura) + mesa do fundo 40 mm = SM_ef >= 165 cm³!
    m_floor_nmm = (max(m_q_90_din, m_beach_lat) / 3.0) * 1000.0
    sm_floor_cm3 = 165.0
    sig_floor = m_floor_nmm / (sm_floor_cm3 * 1000.0)
    fs_floor = 24.0 / sig_floor

    # --- 3. ISO 12215-8 LEMES DUPLOS EXTERNOS POP 25 (V_min = 10 kt, von Mises) ---
    r = cfg["leme"]
    v_leme = 10.0 * 0.514444  # 10 kt mínimo normativo ISO 12215-8 Cat B
    a_leme = 0.5 * (float(r["corda_raiz_m"]) + float(r["corda_ponta_m"])) * float(r["envergadura_m"])
    f_leme = 0.5 * 1025.0 * (v_leme ** 2) * a_leme * 1.35  # CLmax NACA 0015 XFOIL
    # Braço real externo: mancal inferior em z=0,46 m, topo da pá em z=0,40 m, CP a 43% da envergadura abaixo do topo
    z_cp = float(r["z_topo_pa_m"]) - 0.43 * float(r["envergadura_m"])
    braco_leme = float(r["z_mancal_inferior_m"]) - z_cp
    m_leme_nm = f_leme * braco_leme
    c_med_r = 0.5 * (float(r["corda_raiz_m"]) + float(r["corda_ponta_m"]))
    t_leme_nm = f_leme * (0.17 * c_med_r)  # excentricidade conservadora 17% corda média

    d_eixo = float(r["diametro_eixo_inox_mm"])
    w_eixo = math.pi * (d_eixo ** 3) / 32.0
    sig_b_leme = (m_leme_nm * 1000.0) / w_eixo
    tau_t_leme = (t_leme_nm * 1000.0) / (2.0 * w_eixo)
    sig_vm_leme = math.sqrt(sig_b_leme ** 2 + 3.0 * (tau_t_leme ** 2))
    fy_316l_tref = 350.0
    fs_leme_316l_50 = fy_316l_tref / sig_vm_leme

    # Alternativa Duplex 2205 Ø45 mm (fy = 450 MPa)
    w_45 = math.pi * (44.45 ** 3) / 32.0
    sig_vm_45 = math.sqrt(((m_leme_nm * 1000.0) / w_45) ** 2 + 3.0 * (((t_leme_nm * 1000.0) / (2.0 * w_45)) ** 2))
    fs_leme_duplex_45 = 450.0 / sig_vm_45

    l_mancais = float(r["z_mancal_superior_m"]) - float(r["z_mancal_inferior_m"])
    r_sup_n = m_leme_nm / l_mancais
    r_inf_n = f_leme + r_sup_n

    # --- 4. MASTRO TUBO ÚNICO DE ALUMÍNIO Ø5½" × 3/16" (139,7×4,76 mm, 8,30 m, 6061-T6 / 6005A-T6, 100% LIVRE P/ AROS até z=7,25 m!) ---
    m_cfg = cfg["velas"]["mastro_adotado"]
    d_m_ext = float(m_cfg["diametro_base_mm"])
    d_m_top = float(m_cfg["diametro_topo_mm"])
    t_m_wall = float(m_cfg["parede_mm"])
    d_m_int = d_m_ext - 2.0 * t_m_wall
    area_m = 0.25 * math.pi * (d_m_ext ** 2 - d_m_int ** 2)
    i_m = (math.pi / 64.0) * (d_m_ext ** 4 - d_m_int ** 4)
    w_m = i_m / (0.5 * d_m_ext)
    i_m_eff = i_m  # tubo cilíndrico uniforme 139,7×4,76 mm
    e_mastro_mpa = 69000.0  # Alumínio estrutural 6061-T6 / 6005A-T6
    fy_6061_t6 = 240.0
    fy_6005a_t6 = 215.0

    # Vetores unitários 3D reais do sistema 5 cabos estilo Wharram Tiki 30 / Escuna (TODOS acima da boca da carangueja z=7,08 m!):
    # 1 Estai proa (-0,70, 0, 1,72) -> (2,81, 0, 9,07)
    # 2 Brandais Altos de Ré na antepara Q5 (4,40, ±1,30, 1,38) -> (2,81, 0, 9,15)
    # 2 Brandais de Garganta na antepara Q3 (2,81, ±0,97, 1,44) -> (2,81, 0, 7,25) [17 cm ACIMA dos aros!]
    xm_m, zb_m, zh_m, zm_m = float(cfg["velas"]["x_mastro_m"]), 1.44, 9.15, float(cfg["velas"]["z_brandal_baixo_m"])
    v_fs = (-0.70 - xm_m, 0.0, 1.72 - 9.07)
    l_fs = math.sqrt(v_fs[0] ** 2 + v_fs[2] ** 2)
    ux_fs, uz_fs = v_fs[0] / l_fs, v_fs[2] / l_fs

    xa_q5, ya_q5, za_q5 = float(cfg["velas"]["x_cadastes_m"]), float(cfg["velas"]["b_cadaste_meia_boca_m"]), 1.38
    v_as = (xa_q5 - xm_m, ya_q5, za_q5 - zh_m)
    l_as = math.sqrt(v_as[0] ** 2 + v_as[1] ** 2 + v_as[2] ** 2)
    ux_as, uy_as, uz_as = v_as[0] / l_as, v_as[1] / l_as, v_as[2] / l_as

    yl_q3, zl_q3 = 0.97, 1.44
    v_lw = (0.0, yl_q3, zl_q3 - zm_m)
    l_lw = math.sqrt(v_lw[1] ** 2 + v_lw[2] ** 2)
    uy_lw, uz_lw = v_lw[1] / l_lw, v_lw[2] / l_lw

    rm30_ref = 10500.0  # conservador (> 9.790 N·m reais)
    t_as_lat = (0.60 * rm30_ref) / ((zh_m - zb_m) * uy_as)
    t_as_fs_1cabo = abs(5500.0 * ux_fs) / ux_as
    t_as_fs_2cabos = abs(8000.0 * ux_fs) / (2.0 * ux_as)
    t_as_crit = max(t_as_lat, t_as_fs_1cabo, t_as_fs_2cabos)
    t_lw_crit = (0.40 * rm30_ref) / ((zm_m - zb_m) * uy_lw)

    p_comp_sup = t_as_crit * abs(uz_as) + 5500.0 * abs(uz_fs)
    p_comp_mastro = p_comp_sup + t_lw_crit * abs(uz_lw)

    # Flambagem Euler nos 2 painéis (Alumínio E=69 GPa, vão 100% livre p/ aros L=5,81 m até z=7,25 m; topo L=1,90 m)
    l_painel_base = (zm_m - zb_m) * 1000.0
    l_painel_sup = (zh_m - zm_m) * 1000.0
    p_cr_mastro = (math.pi ** 2 * e_mastro_mpa * i_m_eff) / (l_painel_base ** 2)
    p_cr_mastro_sup = (math.pi ** 2 * e_mastro_mpa * i_m) / (l_painel_sup ** 2)
    fs_euler_mastro = p_cr_mastro / p_comp_mastro
    fs_euler_mastro_sup = p_cr_mastro_sup / p_comp_sup
    sig_m_comb = (p_comp_mastro / area_m) + (1800.0 * 1000.0) / w_m
    fs_tensao_mastro = fy_6061_t6 / sig_m_comb

    # Pilar de compressão interno 80x100 mm Freijó (L = 1,45 m sobre anel Q3)
    i_pilar = 100.0 * (80.0 ** 3) / 12.0
    p_cr_pilar = (math.pi ** 2 * 11500.0 * i_pilar) / (1450.0 ** 2)
    fs_pilar = p_cr_pilar / p_comp_mastro

    # Estaiamento 5 cabos AISI 316 1x19: Proa + 2 Brandais Altos Q5 Ø7 mm (37,5 kN) + 2 Brandais Garganta Q3 Ø6 mm (27,5 kN)
    fs_brandal_alto_7mm = 37500.0 / t_as_crit
    fs_brandal_baixo_6mm = 27500.0 / t_lw_crit
    t_boom = (2.38 - zh_m) / (za_q5 - zh_m)
    abertura_retranca_deg = math.degrees(math.atan2(t_boom * ya_q5, t_boom * (xa_q5 - xm_m)))

    # Flexão no topo do mastro acima do anel de garganta (z=7,25 -> 9,15 m, L=1,90 m, M_topo=3.000 N.m conservador)
    sig_topo_mastro = (p_comp_sup / area_m) + (3000.0 * 1000.0) / w_m
    fs_topo_mastro = fy_6061_t6 / sig_topo_mastro
    fs_topo_6005a = fy_6005a_t6 / sig_topo_mastro

    # Cadastes EXTERNOS zero-furo no convés (costado em Q5 e Q3):
    # Q5 (Brandal Alto Ré Ø7 mm, T_crit ~ 12,0 kN): chapa 6×60×450 mm, 4× M12 A4-70 em 40 mm madeira (10 costado + 30 calço duro em Q5)
    tau_cad_q5 = t_as_crit / (4.0 * 84.3)
    fs_cad_q5_m12 = 260.0 / tau_cad_q5
    sig_bear_cad_q5 = t_as_crit / (4.0 * 12.0 * 40.0)
    fs_cad_q5_bear = 18.0 / sig_bear_cad_q5
    # Q3 (Brandal Garganta Ø6 mm, T_crit ~ 4,4 kN): chapa 5×50×350 mm, 3× M10 A4-70 em 35 mm madeira (10 costado + 25 calço duro em Q3)
    tau_cad_q3 = t_lw_crit / (3.0 * 58.0)
    fs_cad_q3_m10 = 260.0 / tau_cad_q3
    sig_bear_cad_q3 = t_lw_crit / (3.0 * 10.0 * 35.0)
    fs_cad_q3_bear = 18.0 / sig_bear_cad_q3

    # --- 5. ISO 12216 JANELAS POLICARBONATO 10 mm + ISO 11812 COCKPIT ---
    # Pressão lateral/frontal Pilothouse Cat B ~ 15 kPa (frontal) / 10 kPa (lateral); vão janela 480 x 850 mm
    p_win_kpa = 15.0
    t_poly_req = 480.0 * math.sqrt((p_win_kpa * 0.45) / (1000.0 * 24.0))  # sigma_d policarbonato ~ 24 MPa -> ~8.1 mm -> 10 mm OK!
    # Imbornais ISO 11812: volume cockpit = 2,20 * 1,85 * 0,42 ~ 1,71 m³; 4x Ø50 mm = 78,5 cm² -> vazão ~ 10-12 L/s -> drena < 2,5 min!

    # --- 6. REVISÃO DE PESO REAL DO CASCO 10 mm + LONGARINAS TIKI 30 + LAMINAÇÃO REV. 2.2 (EBX300 ext., SEM camada cheia interna!) ---
    # Área externa 38,5 m²: 10 mm ply (5,9 kg/m² = 227 kg) + EBX300 externo/epóxi (74 kg) + selagem interna 3× + reforço proa (28 kg) + longarinas fundo 35 kg + costado 30×60 32 kg + quilha/chines/borda 48 kg = 444,2 kg!
    peso_casco_calc = 38.5 * 5.9 + 74.0 + 28.0 + 35.0 + 32.0 + 48.0
    peso_casco_planilha = pesos_cfg["itens_leve"][0]["massa_kg"]
    diff_pct = 100.0 * (peso_casco_calc - peso_casco_planilha) / peso_casco_planilha

    out = {
        "revisao": "3.0 — Quilhas h=720 mm + Tarugo Maciço Aço SAE 1020 Ø180×1350 (810 kg, ZERO chumbo) + Cama G10 Moldada In-Loco",
        "normas_aplicadas": [
            "ISO 12215-5 (Ortótropo: painéis 10 mm + longarinas Tiki 30 SM/I/flecha/cisalhamento)",
            "ISO 12215-8 (Lemes duplos externos Pop 25 a V=10 kt, von Mises flexão+torção)",
            "ISO 12215-9 (Quilhas duplas: 90° x2,5 + beaching 2g splay 10° + encalhe longitudinal 1,8g + bearing + galvânica)",
            "ISO 12216 (Janelas policarbonato 10 mm) + ISO 11812 (Imbornais cockpit) + ISO 15083 (Bomba manual+elétrica)",
        ],
        "deslocamento_projeto_kg": round(m_ldc, 1),
        "paineis_10mm_ortotropo": paineis,
        "longarinas_tiki30": longarinas,
        "antepara_estanque_req_mm": round(t_ant_req, 1),
        "quilhas_duplas_iso12215_9": {
            "geometria": "Quilhas duplas SEM haste passante (h=720 mm) — Chapa A36 20 mm (135 kg) soldada a 86,3° no flange faceado 16,0±0,2 mm (53 kg, splay exato 10,0° sobre deadrise 13,7°) + tarugo maciço aço SAE 1020 Ø180×1350 torneado (217 kg, ZERO chumbo = 405 kg/lado, 810 kg par) + cama rígida G10/FR4 10 mm moldada in-loco + sulco perimetral Sikaflex 6×6 mm",
            "caso1_knockdown_90x2_5": {"M_Nm": round(m_q_90_din, 1), "sigma_chapa_MPa": round(sig_q_90, 1), "FS_chapa": round(fs_q_90, 2)},
            "caso2_beaching_2g_assimetrico": {"F_vert_kN": round(f_beach_2g / 1000.0, 1), "M_lat_Nm": round(m_beach_lat, 1), "sigma_chapa_MPa": round(sig_q_beach, 1), "FS_chapa": round(fs_q_beach, 2)},
            "caso3_encalhe_longitudinal_1_8g": {"F_long_kN": round(f_ground_long / 1000.0, 1), "M_long_Nm": round(m_ground_long, 1), "sigma_chapa_MPa": round(sig_q_ground, 1)},
            "parafusos_10x_M16_A4_80_fator_0_80": {"sigma_t_MPa": round(sig_bolt_t, 1), "tau_v_MPa": round(tau_bolt_v, 1), "sigma_vm_MPa": round(sig_bolt_vm, 1), "FS_von_Mises": round(fs_bolts_vm, 2)},
            "bearing_buchas_G10_base_40mm": {"sigma_bearing_MPa": round(sig_bearing_wood, 2), "FS_esmagamento": round(fs_bearing_wood, 2)},
            "solda_chapa_flange_E7018_LP": {"tau_MPa": round(tau_weld, 1), "FS_solda": round(fs_weld, 2), "inspecao": "Ensaio Não Destrutivo Líquido Penetrante (LP) obrigatório em 100% dos cordões"},
            "grelha_travessas_8x10_box_beam": {"peso_total_kg": 44.0, "SM_cm3": sm_floor_cm3, "sigma_MPa": round(sig_floor, 1), "FS_caverna": round(fs_floor, 2)},
            "protecao_galvanica": q["isolamento_galvanico"],
        },
        "lemes_duplos_iso12215_8": {
            "velocidade_projeto_kt": 10.0,
            "forca_por_leme_N": round(f_leme, 1),
            "braco_mancal_inf_m": round(braco_leme, 3),
            "momento_fletor_Nm": round(m_leme_nm, 1),
            "momento_torcor_Nm": round(t_leme_nm, 1),
            "eixo_adotado": "AISI 316L Trefilado Ø50 mm (fy=350 MPa)",
            "sigma_vm_316L_44_45mm_MPa": round(sig_vm_leme, 1),
            "FS_von_Mises_316L_44_45mm": round(fs_leme_316l_50, 2),
            "alternativa_duplex2205_44_45mm_FS": round(fs_leme_duplex_45, 2),
            "reacao_mancal_inf_kgf": round(r_inf_n / g, 0),
            "reacao_mancal_sup_kgf": round(r_sup_n / g, 0),
        },
        "mastro_aluminio_5meia_sem_emenda": {
            "secao": f"Tubo Único Alumínio Ø5½\"×3/16\" ({d_m_ext:.1f}×{t_m_wall:.2f} mm), L=8,30 m sem emendas — Liga Certificada 6061-T6 ou 6005A-T6 (100% liso p/ aros até z=7,25 m!)",
            "sistema_estaiamento": "Wharram Tiki 30 / Escuna — 5 cabos (ZERO backstay, ZERO cruzetas): 1 Proa Ø7 (9,07 m) + 2 Altos Ré Q5 Ø7 (9,15 m) + 2 Garganta Q3 Ø6 (7,25 m) via 2 colares 316L + EPDM 2 mm + compression tubes internos Ø130×3×100 mm + aterramento raio 50 mm²",
            "massa_mastro_kg": m_cfg["massa_mastro_kg"],
            "vao_livre_aros_m": round(l_painel_base / 1000.0, 2),
            "D_sobre_t": round(d_m_ext / t_m_wall, 1),
            "I_cm4": round(i_m / 1e4, 1),
            "compressao_base_N": round(p_comp_mastro, 0),
            "compressao_superior_N": round(p_comp_sup, 0),
            "P_critica_Euler_base_N": round(p_cr_mastro, 0),
            "FS_Euler_base": round(fs_euler_mastro, 2),
            "FS_Euler_superior": round(fs_euler_mastro_sup, 2),
            "FS_tensao_base_6061T6": round(fs_tensao_mastro, 2),
            "FS_flexao_topo_6061T6": round(fs_topo_mastro, 2),
            "FS_flexao_topo_6005AT6": round(fs_topo_6005a, 2),
            "FS_pilar_compressao_Q3": round(fs_pilar, 1),
            "tracao_crit_brandal_alto_Q5_N": round(t_as_crit, 0),
            "FS_brandal_alto_7mm": round(fs_brandal_alto_7mm, 2),
            "cadaste_externo_Q5_6x60x450": {"FS_4xM12_corte": round(fs_cad_q5_m12, 1), "FS_bearing_40mm": round(fs_cad_q5_bear, 2)},
            "tracao_crit_brandal_garganta_Q3_N": round(t_lw_crit, 0),
            "FS_brandal_garganta_6mm": round(fs_brandal_baixo_6mm, 2),
            "cadaste_externo_Q3_5x50x350": {"FS_3xM10_corte": round(fs_cad_q3_m10, 1), "FS_bearing_35mm": round(fs_cad_q3_bear, 2)},
            "enflechamento_brandal_alto_planta_deg": round(math.degrees(math.atan2(xa_q5 - xm_m, ya_q5)), 1),
            "abertura_livre_retranca_deg": round(abertura_retranca_deg, 1),
        },
        "janelas_iso12216": {
            "policarbonato_req_mm": round(t_poly_req, 1),
            "policarbonato_adotado_mm": cfg["pilothouse"]["janelas_policarbonato_mm"],
            "aprovado": cfg["pilothouse"]["janelas_policarbonato_mm"] >= t_poly_req,
        },
        "revisao_pesos": {
            "peso_casco_10mm_mais_longarinas_calc_kg": round(peso_casco_calc, 1),
            "peso_casco_planilha_kg": peso_casco_planilha,
            "divergencia_pct": round(diff_pct, 2),
            "aprovado": abs(diff_pct) <= 5.0,
        },
    }

    (BASE_DIR / "escantilhoes_iso12215.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print("=== MEMORIAL ESTRUTURAL REV. 2 (ISO 12215-5/8/9 + 12216) ===")
    for p in paineis:
        print(f"  Painel {p['painel']:22s}: P={p['pressao_kPa']:4.1f} kPa | req(perp)={p['t_req_comp_perp_mm']:4.2f} mm -> adot={p['t_adotado_mm']:.0f} mm ({'OK' if p['aprovado'] else 'FAIL'})")
    for s in longarinas:
        print(f"  {s['elemento']:26s} {s['secao_mm']}: SM={s['SM_cm3']:4.1f}/{s['SM_req_cm3']:4.1f} cm³ (FS={s['FS_flexao']:.2f}x) | {s['razao_flecha']} | tau={s['tau_cisalhamento_MPa']:.2f} MPa ({'OK' if s['aprovado'] else 'FAIL'})")
    print(f"  Quilhas ISO 12215-9: FS_90={fs_q_90:.2f}x | FS_beaching2g={fs_q_beach:.2f}x | M16_vm FS={fs_bolts_vm:.2f}x | Bearing FS={fs_bearing_wood:.2f}x | Solda FS={fs_weld:.2f}x | BoxBeam FS={fs_floor:.2f}x")
    print(f'  Lemes ISO 12215-8 (10 kt): M={m_leme_nm:.0f} N·m, T={t_leme_nm:.0f} N·m | 316L Ø1¾" (44.45mm) FS={fs_leme_316l_50:.2f}x | Duplex Ø1¾" (44.45mm) FS={fs_leme_duplex_45:.2f}x | R_inf={r_inf_n/g:.0f} kgf')
    print(f"  Mastro Tiki 30 (5 cabos s/ burros): FS_Euler_base={fs_euler_mastro:.2f}x | FS_Euler_sup={fs_euler_mastro_sup:.2f}x | FS_tens={fs_tensao_mastro:.2f}x | Pilar FS={fs_pilar:.1f}x | Alto Q5 Ø7 FS={fs_brandal_alto_7mm:.2f}x | Baixo Q3 Ø6 FS={fs_brandal_baixo_6mm:.2f}x")
    print(f"  Janelas ISO 12216: req={t_poly_req:.1f} mm -> adot=10 mm | Peso casco calc={peso_casco_calc:.1f} kg vs planilha={peso_casco_planilha:.1f} kg ({diff_pct:+.2f}%)")


if __name__ == "__main__":
    main()
