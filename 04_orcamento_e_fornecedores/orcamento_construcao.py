#!/usr/bin/env python3
"""
Estimativa Detalhada de Custo de Construção — MINUANO 26 (Brasil / SC — 2026)
Gera 3 cenários realistas (Ultra-Enxuto DIY, Enxuto Funcional Novo, Completo/Terceirizado),
fluxo de caixa por etapa de obra e gráfico resumo.
"""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib_naval")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent

# (Etapa_Fluxo, Categoria, Item, Cenario_UltraDIY_BRL, Cenario_PadraoManual_BRL, Cenario_Completo_BRL, Nota)
ITENS = [
    ("1. Casco e Estrutura", "Madeira", "Compensado naval 10/12/18/6–9 mm (51 chapas CNC reais 2200×1600 mm ABNT; ~46–47 c/ CAM côncavo)", 16200, 18400, 21200, "22×10 mm + 12×12 mm + 12×18 mm + 5×6–9 mm — 100% sincronizado com M26-NESTING-2200x1600.dxf!"),
    ("1. Casco e Estrutura", "Madeira", "Madeira maciça estrutural + grelha quilhas 8×10 cm (0,75 m³ Garapeira/Freijó)", 3890, 4690, 5490, "Longarinas fundo 28×52 + costado 30×60, vaus 30×55, chines, pilar 8×10, grelha quilhas 8×10 + base 20 mm"),
    ("1. Casco e Estrutura", "Corte", "Serviço de corte CNC Router (M26-NESTING-2200x1600.dxf — chapas 10/12/18 mm)", 0, 3100, 3800, "UltraDIY: corte manual na serra c/ pranchas cotadas"),
    ("1. Casco e Estrutura", "Epóxi/Fibra", "Resina epóxi náutica + endurecedor (110 kg) + cargas técnicas (18 kg)", 9800, 11300, 12700, "Economia de 5 kg epóxi sem camada interna cheia e sem mastro de madeira"),
    ("1. Casco e Estrutura", "Epóxi/Fibra", "Fibra sem manta: 170 m² Biaxial ±45° EBX300 + 35 m² RE190P (e-Composites / Barracuda)", 4300, 4950, 5700, "Casco externo 100% EBX300 + fitas internas EBX300 + convés/pilothouse 1× RE190P + Peel-Ply"),
    ("1. Casco e Estrutura", "Consumíveis", "Lixas, rolos, pincéis, luvas nitrílicas, peel-ply (40 m² + tape 15/25), acetona", 1800, 2400, 3000, "Peel-ply achata costura do EBX300 e reduz 70% do lixamento"),

    ("2. Apêndices e Pintura", "Quilhas", "Quilhas duplas A36 20 mm (h=720 mm) + flange 18→16 faceado + 2× tarugo maciço aço SAE 1020 Ø180×1350 torneado (810 kg, ZERO chumbo) + G10 10 mm", 10400, 12600, 15200, "100% aço maciço torneado (sem chumbo/fundição!), solda full-pen E7018 + LP/UT + faceamento pós-solda + 2× cama rígida G10/FR4 10 mm"),
    ("2. Apêndices e Pintura", "Inox/Lemes", "20× M16×100 DIN 7991 A4-80 + 2× eixos 316L Ø50×1780 h7/h8 + 4 mancais POM (649 kgf) + tie-bar M12", 4900, 5800, 6800, "AISI 316L Ø50 mm, buchas POM L=120/100 e rótulas M12 (Parafusos São José/SC)"),
    ("2. Apêndices e Pintura", "Pilothouse", "Janelas policarbonato compacto 10 mm UV fumê (ISO 12216) + escotilha proa + Sikaflex 295 UV", 2600, 3500, 4800, "Policarbonato 10 mm normativo Cat. B (2× laterais 820×460 + 2× frontais 620×450)"),
    ("2. Apêndices e Pintura", "Pintura", "Primer epóxi barreira (12 L) + tinta PU náutica (10 L) + anti-incrustante (5 L)", 3900, 4600, 6200, "Anti-incrustante indispensável para poita em Floripa"),

    ("3. Mastreação e Velas", "Mastro", "Mastro tubo único alumínio Ø5½\"×3/16\" (8,50 m 6061-T6/6005A-T6) + sapata 316L + colares/compression tubes + raio 50 mm²", 5200, 6900, 9800, "Peça única sem emendas (Farol/Manotaço/distribuidores Sul) + pino UHMW + retranca + carangueja"),
    ("3. Mastreação e Velas", "Estaiamento", "5 cabos AISI 316 1×19 (Ø7 proa/Q5 + Ø6 Q3) + esticadores + 4 cadastes externos Q5/Q3 + preventer", 3300, 3800, 4700, "Cadastes externos zero-furo no convés + buchas epóxi no costado"),
    ("3. Mastreação e Velas", "Velas", "Mestra carangueja (21,5 m², 3 rizos) + Buja (12,9 m²) + enrolador + aros Ø180", 8800, 11500, 17500, "UltraDIY: buja c/ mosquetões; Completo inclui Gennaker 36 m² + snuffer"),
    ("3. Mastreação e Velas", "Convés", "Catracas, moitões, cunhos, trilhos, escotas e adriças poliéster", 3800, 5800, 8200, "UltraDIY: catracas usadas revisadas + ferragens nacionais"),

    ("4. Motor, Interior e Sistemas", "Motor", "Motor 15 HP 2T rabeta 25\" XL (40 kg) + trilho telescópio 1\" (58 cm) + plataforma dobrável 2 níveis + escada MOB", 8200, 11800, 16600, "Submersão real placa anticavitação -26,5 cm DWL + adoçamento no balde"),
    ("4. Motor, Interior e Sistemas", "Piloto", "Piloto automático de cana + controle remoto", 3200, 4200, 5500, "Essencial para operar sozinho de dentro do pilothouse"),
    ("4. Motor, Interior e Sistemas", "Interior/Água", "Porta-potti, chuveiro 12V quente (40 L), tanque 100 L chicanado, bomba elétrica+manual (ISO 15083), fogão gimbal + paiol GLP/detector", 3900, 5600, 7600, "Inclui bomba manual obrigatória Cat. B + solenoide/detector GLP ISO 10239"),
    ("4. Motor, Interior e Sistemas", "Elétrica DIY", "LiFePO4 12V 200Ah + BMS/Classe T 250A + 2× painéis 150 W + MPPT + cabos estanhados + VHF + RPi/AIS", 4200, 5400, 7200, "Bateria marinha LiFePO4 segura (ISO 13297) — sem risco térmico das 18650 NMC"),
    ("4. Motor, Interior e Sistemas", "Fundeio/Seg.", "Âncora 12 kg + 15 m corrente 8 mm + 40 m cabo + salvatagem + ART/registro", 3200, 4300, 6200, "Inclui reserva para ART Engenheiro Naval CREA e Capitania (NORMAM-211)"),
]

# Mão de obra e horas estimadas (Rev. 2.2: -40h sem fibra interna cheia e -35h sem marcenaria mastro madeira!)
HORAS = {
    "corte_e_emendas_scarf": 65,
    "picadeiro_16_frames_fechamento": 145,
    "laminacao_ebx300_ext_e_cantos_int": 110,
    "quilhas_g10_e_lemes_50mm": 95,
    "interior_conves_re190p_pilothouse": 190,
    "fairing_primer_pintura": 105,
    "mastro_aluminio_sistemas_eletrica": 65,
}


def main() -> None:
    tot_diy = sum(i[3] for i in ITENS)
    tot_pad = sum(i[4] for i in ITENS)
    tot_com = sum(i[5] for i in ITENS)

    # Agrupamento por etapa de fluxo de caixa
    etapas = {}
    for et, cat, item, d, p, c, nota in ITENS:
        if et not in etapas:
            etapas[et] = {"ultra_diy": 0, "enxuto_novo": 0, "completo": 0}
        etapas[et]["ultra_diy"] += d
        etapas[et]["enxuto_novo"] += p
        etapas[et]["completo"] += c

    # Salva CSV
    csv_path = BASE_DIR / "orcamento_construcao.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["etapa", "categoria", "item", "ultra_diy_brl", "enxuto_novo_brl", "completo_brl", "observacao"])
        for row in ITENS:
            w.writerow(row)
        w.writerow(["TOTAL", "", "Soma de materiais e equipamentos (sem aluguel de galpão)", tot_diy, tot_pad, tot_com, "Mão de obra própria (~775 h)"])

    resumo = {
        "referencia": "Brasil / Florianópolis-SC — 2026 (mão de obra própria; aluguel eventual de galpão não incluso)",
        "horas_estimadas_construcao": sum(HORAS.values()),
        "horas_detalhamento": HORAS,
        "totais_brl": {
            "cenario_1_ultra_diy": tot_diy,
            "cenario_2_enxuto_funcional": tot_pad,
            "cenario_3_completo_com_gennaker_motor_novo": tot_com,
        },
        "fluxo_caixa_por_etapa_brl": etapas,
        "custo_por_pe_enxuto_brl": round(tot_pad / 25.6, 0),
        "comparacao_mercado": "Um veleiro pilothouse/cruzeiro de 25-26 pés novo de estaleiro custa entre R$ 350.000 e R$ 580.000. Construção artesanal economiza ~65% a 75%.",
    }
    (BASE_DIR / "orcamento_construcao.json").write_text(json.dumps(resumo, indent=2, ensure_ascii=False), encoding="utf-8")

    # Gráfico de custos por etapa e comparação de cenários
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), gridspec_kw={"width_ratios": [1.35, 1.0]})

    et_labels = list(etapas.keys())
    x = range(len(et_labels))
    w_bar = 0.26
    ax1.bar([i - w_bar for i in x], [etapas[e]["ultra_diy"] / 1000 for e in et_labels], width=w_bar, color="#2f855a", label=f"Ultra-DIY (R$ {tot_diy/1000:.1f}k)")
    ax1.bar(x, [etapas[e]["enxuto_novo"] / 1000 for e in et_labels], width=w_bar, color="#2b6cb0", label=f"Enxuto Novo (R$ {tot_pad/1000:.1f}k)")
    ax1.bar([i + w_bar for i in x], [etapas[e]["completo"] / 1000 for e in et_labels], width=w_bar, color="#c05621", label=f"Completo c/ Gennaker (R$ {tot_com/1000:.1f}k)")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels([e.replace(". ", ".\n") for e in et_labels], fontsize=8.8)
    ax1.set_ylabel("Investimento (R$ mil)")
    ax1.set_ylim(0, 54)
    ax1.set_title("Minuano 26 — Fluxo de Caixa por Etapa da Obra")
    ax1.grid(True, axis="y", alpha=0.35)
    ax1.legend(fontsize=8.5)

    # Pizza da distribuição do cenário Enxuto Novo
    vals_et = [etapas[e]["enxuto_novo"] for e in et_labels]
    ax2.pie(vals_et, labels=[f"{e.split('. ')[1]}\nR$ {v/1000:.1f}k" for e, v in zip(et_labels, vals_et)],
            autopct="%1.0f%%", startangle=140, colors=["#2b6cb0", "#319795", "#d69e2e", "#805ad5"], textprops={"fontsize": 8.5})
    ax2.set_title(f"Distribuição — Cenário Enxuto Novo\nTotal: R$ {tot_pad:,.0f} (~775 h obra)".replace(",", "."))

    plt.tight_layout()
    plt.savefig(BASE_DIR / "orcamento_fluxo_caixa.png", dpi=170)
    plt.close(fig)

    print(f"Cenário 1 (Ultra-DIY):     R$ {tot_diy:>9,.0f}".replace(",", "."))
    print(f"Cenário 2 (Enxuto Novo):   R$ {tot_pad:>9,.0f}".replace(",", "."))
    print(f"Cenário 3 (Completo):      R$ {tot_com:>9,.0f}".replace(",", "."))
    print(f"Horas estimadas de obra:   {sum(HORAS.values())} horas")
    for e, v in etapas.items():
        print(f"  {e:30s} | DIY: R$ {v['ultra_diy']:>6,.0f} | Enxuto: R$ {v['enxuto_novo']:>6,.0f} | Comp: R$ {v['completo']:>6,.0f}".replace(",", "."))


if __name__ == "__main__":
    main()
