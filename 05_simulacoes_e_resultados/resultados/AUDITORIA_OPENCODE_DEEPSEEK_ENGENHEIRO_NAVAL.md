# Auditoria Independente — Engenheiro Naval Sênior & Mestre Construtor CNC (OpenCode + DeepSeek)

> **Nota Histórica (Versão 3.0):** Este documento preserva integralmente o parecer de auditoria independente conduzido sobre a revisão inicial (Rev. 2.1/2.2, com lastro de 920 kg). **Todos os bloqueios estruturais, de caldeiraria, CNC e usinagem apontados abaixo foram integralmente corrigidos** na consolidação da **Versão 3.0** — que evoluiu ainda o par de quilhas para **chapa A36 20 mm `h = 720 mm` + tarugo maciço torneado de aço SAE 1020 `Ø180×1.350 mm` (`810 kg` = `28,3%`, ZERO chumbo)**, conforme `resultados_minuano26.json`, `escantilhoes_iso12215.json` e o Relatório de Engenharia v3.0.

- **Projeto:** Veleiro **Minuano 26 (Rev. 2.1)**
- **Agente configurado no OpenCode:** `.opencode/agents/engenheiro-naval.md`
- **Modelo utilizado:** `opencode/deepseek-v4.1-flash-free` (sessão `ses_d46174ae5ffeH5OvXJDNi4idIw`, 3 rodadas contínuas, 10.476 tokens de raciocínio + 4.347 tokens de parecer, complementado por extração programática das 49 camadas de `M26-LOFT.dxf` + 3 DXFs de `moldes/` e inspeção visual das 10 pranchas `M26-*`, prancha de solda do leme e suporte do motor)
- **Data:** 2026-12-27

---

## 1. Resumo Executivo & Veredito de Prontidão (OpenCode DeepSeek)

> **Nota de Prontidão para Oficina, Corte CNC e Caldeiraria: `3 / 10`**  
> **Veredito do DeepSeek:** O conceito geral e o Manual Rev. 2.1 estão bem encaminhados, mas **o pacote de fabricação (DXFs + Pranchas + Caldeiraria + Tornearia) AINDA NÃO PODE SER LIBERADO PARA CORTE OU FABRICAÇÃO** antes de resolver bloqueios reais de CNC, pranchas desatualizadas com contradições perigosas (ex.: leme Ø45 vs Ø50 mm) e 5 pontos críticos de engenharia naval.

---

## 2. Como Construtor / Operador CNC / Caldeireiro / Torneiro — O Que Falta Cotar e Trava a Oficina

### 2.1 Router CNC Madeira (`pranchas_construcao/M26-LOFT.dxf` — 49 camadas, 243 entidades)

| Item / Peça | Situação Real no DXF / Pranchas | O Que Trava o Operador CNC ou Marceneiro | Correção Necessária Antes de Cortar |
| :--- | :--- | :--- | :--- |
| **Frames Q4–Q8 e F6 (> 2200 mm)** | `Q4` (2288), `Q5` (2582), `Q6` (2746), `Q7` (2704), `Q8` (2502), `F6` (2376) estão **inteiros** | Não cabem numa chapa padrão BR (`2200×1600 mm`) sem linha de emenda/divisão | Dividir em metades/subpeças com junta/tala ou *scarf* cotado e nesting em chapas `2200×1600` |
| **Painéis do Casco (7,6–8,0 m)** | `PAINEL_1/2/3` inteiros no `M26-LOFT.dxf` | Não há subpainéis já divididos com sobra de 80 mm para *scarf* 1:8 nem nesting por chapa | Gerar DXF de corte com os subpainéis já fatiados, numerados, com sentido de fibra e *scarf* |
| **Convés Proa, Lateral e Teto PH** | `CONVES_PROA` (2900×1996), `PH_LATERAL` (2450×820), `PH_TETO` (2330×1720) > 2200×1600 | Também excedem a chapa comercial sem linha de divisão/emenda | Dividir e aninhar em chapas `2200×1600` com indicação de emenda sobre vaus |
| **Recortes internos de Q2–Q6 e Q1** | `FRAME_Q1..Q6` têm apenas 1 contorno externo no DXF | Portas, corredor 600, abertura beliche 1096, soleira 1020 e tampa Ø400 **NÃO existem no DXF** e faltam alturas/raios nas pranchas | Incluir todos os recortes internos no DXF com raios `R ≥ 50 mm` cotados |
| **Entalhes (`NOTCHES_Q1..Q8`, `F1..F6`)** | Retângulos fechados em camada separada, **sem booleano** | Se o operador cortar ambas as camadas, destrói a borda ou não abre o entalhe; cantos vivos 90° não fecham com fresa Ø6–8 mm | Aplicar operação booleana no contorno do frame + adicionar ***dogbones* `R = 3–4 mm`** nos cantos internos + camada de gravação |
| **2 Janelas Frontais (620×450)** | Desenhadas na prancha PNG, **AUSENTES no DXF** (`PILOTHOUSE_JANELAS_10mm` só tem as 2 laterais!) | Operador corta o para-brisa fechado; faltam raios de canto (`R=30 mm`), posição exata e folga térmica | Adicionar as 2 janelas frontais no DXF + cotas das bordas + ângulo do para-brisa |
| **Peças 100% AUSENTES no DXF** | Não existem em nenhuma camada | **Convés laterais, piso/bancos/paiol GLP do cockpit, antepara ré do pilothouse, tábua de tempestade (*washboard*), roda de proa laminada, grelha das quilhas (80×100 / 40×40 / base 20×180×1420) e móveis internos** | Criar camadas CNC individuais (ou pranchas cotadas 1:1) para todas essas peças |
| **Marcações de Referência (Datum)** | Sem camada de gravação/risco | Sem linha de centro (CL), linha d'água (DWL), face de referência, numeração de peça e lado de chanfro (*bevel*) gravados a laser/fresa | Criar camada `ENGRAVE_CL_DWL_ID` para gravação leve na CNC antes do corte |

### 2.2 Caldeiraria e Solda das Quilhas Duplas (Aço A36 20 mm + Flange 16 mm + Bulbo Ø180×1350 = 460 kg/lado)
1. **Ângulo de solda chapa–flange omisso (`M26-appendages.png`):** o fundo tem *deadrise* ~13° na meia-nau e leve torção cônica longitudinal de `x = 2925` a `x = 4305`, mas o projeto pede *splay* de `10°` com flange oblongo plano `1380×320×16 mm` — **não existe cota do ângulo de inclinação entre a chapa de 20 mm e o flange**, nem detalhe de cunha/ajuste para a torção do fundo!
2. **Procedimento de solda estrutural incompleto:** faltam preparação de chanfro (45°/60° em K ou duplo-V), nariz de raiz, abertura, especificação de solda **penetração total (*full-pen*) E7018** de baixo hidrogênio, preaquecimento/temperatura interpasse, sequência anti-empenamento (*back-step* alternado) e ensaio LP/UT.
3. **Empenamento térmico do flange 1380×320×16 mm:** soldar 2×1380 mm de cordão pesado em chapa de 16 mm vai empenar o flange ("embarcar"). Falta especificar **sobremetal e usinagem/faceamento pós-solda** com tolerância de planicidade, além de furar/escariar **após** a solda e faceamento!
4. **Camada `QUILHA_FLANGE_M16_FURACAO` ambígua:** mistura 12 círculos com **Ø16,5 mm e Ø17,0 mm** na mesma camada, sem separar flange de contrachapa, sem cota de diâmetro/profundidade/tolerância do escariado 90° DIN 7991 e sem indicação da face de escariado.
5. **Enchimento e CG do bulbo Ø180×1350 mm (460 kg):** não especifica espessura da parede do tubo do bulbo, tampas cônicas/ogivas, janela de enchimento, proporção exata de barras de aço/chumbo para fechar 460 kg/lado, coordenada exata do CG do bulbo pronto e selagem/proteção anticorrosiva interna.

### 2.3 Tornearia e Solda dos Lemes Duplos (Ø50 mm), Suporte do Motor 15 HP e Plataforma
1. **CONTRADIÇÃO FATAL DE FABRICAÇÃO:** as duas pranchas executivas existentes — `moldes/prancha_usinagem_solda_leme.png` e `calculos/suporte_motor_popa_15hp_2t.png` — ainda cotam **eixo Ø44,45 / Ø45,00 mm, L = 1250 mm, R_inf = 448 kgf e rótulas M10**, enquanto o projeto Rev. 2 exige **AISI 316L trefilado Ø50 mm, L ≈ 1780 mm, R_inf = 649 kgf e rótulas M12**! Se entregar a prancha de usinagem ao torneiro hoje, ele fabrica a peça **43% mais fraca em inércia** e curta demais!
2. **Falta de tolerâncias das buchas POM/Delrin e coaxialidade dos mancais:** não há tolerância de ajuste eixo–bucha em água salgada (folga diametral, interferência no alojamento, dilatação higroscópica, rasgos d'água), nem **cotas X/Y/Z no espelho Q8** para garantir coaxialidade e perpendicularidade entre mancal superior (`z=1260`) e inferior (`z=460`).
3. **Serralheria sem prancha executiva:** não existem desenhos cotados/DXF do **trilho telescópio inox 1"** do motor 15 HP 2T 25" XL (curso 58 cm, travas, roldanas, placa do motor) nem da **plataforma dobrável de 2 níveis** (dobradiças, travas, cabos, reforços internos no espelho).

### 2.4 Usinagem e Serralheria do Mastro Tubo Único de Alumínio Ø5½" × 3/16" (`139,7×4,76 mm`, 8,30 m)
Faltam desenhos executivos cotados (torneiro/serralheiro) para fabricar as peças do mastro novo:
- **Sapata inox 316 (8 mm) em Q3:** *footprint*, furação, isolamento galvânico e escoamento;
- **Pino/plugue base UHMW/Al Ø129×150 mm:** tolerância exata de encaixe nos `130,2 mm` internos, pinos de trava/cisalhamento e posição dos 2 drenos Ø8 mm;
- **2 colares externos inox 316 (`z=7,25 m` e `z=9,15 m`):** desenvolvimento da cinta `4×40 mm`, dimensões das orelhas/furos dos estais, espessura do isolador EPDM/G10 e **desenho dos *compression tubes* internos** (Ø externo/interno, comprimento exato e fixação);
- **Topo do mastro:** caixa de roldanas (diâmetro de polias, eixos, saída das adriças, reforço de recorte e tampa vedada);
- **Carangueja, retranca e aros:** desenho do garfo/boca da carangueja com forro de couro/UHMW, retranca/vang e especificação dos aros Ø180 mm (largura, espessura e passo).

---

## 3. Tabela Mestre de Contradições entre os Documentos do Pacote

| Item | Manual Rev. 2.1 / `PROJETO.md` | Documentos Desatualizados / Conflitantes | Impacto |
| :--- | :--- | :--- | :--- |
| **Chapas compensado** | **42 chapas** (9 de 12 mm) | `orcamento_construcao.py`: **37 chapas** (incl. 15 mm!); `nesting_resumo.json`: **40 chapas** (7 de 12 mm) | Erro de compra na madeireira |
| **Eixo/Leme/Mancais** | **Ø50 mm**, L~1780, R_inf=649 kgf, M12 | `prancha_usinagem_solda_leme.png`, `suporte_motor_popa_15hp_2t.png`, `orcamento_construcao.py`: **Ø45 mm, L=1250, R_inf=448 kgf, M10** | **CRÍTICO:** risco de fabricar eixo subdimensionado (-43% inércia) |
| **Mastro** | **Alumínio Ø5½"×3/16"** (45,2 kg, inteiro) | `M26-sailplan.png`, `relatorio_engenharia.tex` (cita até "31,5 kg" na L112!), `M26-especificacoes_e_bom.md`, `parametros_casco.json`, `pesos_cg.json`, `escantilhoes_iso12215.py` ainda com **madeira Birdsmouth** | Divergência geral entre manual e projeto |
| **Fibra de vidro** | Ext. 100% **EBX300** (170 m²), Int. **só cantos**, Convés **1× RE190P** (35 m²) | `M26-cadastes_e_fixacao_quilha.png`, `M26-frames1/2`, `orcamento_construcao.py` (155 m²), `relatorio_engenharia.tex` ainda citam tecido 300 g/m² genérico e encapsulamento 2×300 interno | Erro de compra de tecido e resina |
| **Longarinas Costado & DWL** | **`30×60 mm`** e **DWL `422 mm`** | `M26-structure.png` legenda diz **`28×55 mm`** e **`DWL 406 mm`** | Erro de corte de madeira e pintura da linha d'água |
| **Espelho Q8** | **36 mm** (`2×18 mm`) | `parametros_casco.json`, `M26-frames2.png`, `suporte_motor` (`15+20=35 mm`): **35 mm** | Pequena diferença de espessura/parafusos |
| **Bulbo & Janelas (Orçamento)** | Bulbo **Ø180×1350 mm**; Janelas **10 mm** | `orcamento_construcao.py`: bulbo **Ø168×1520 mm**, janelas **8 mm**, motor 38 kg rabeta longa | Orçamento defasado |
| **Longarina Fundo × Quilha** | Manual pede base intacta 40 mm + 2× vigas 40×40 + 3× travessas 80×100 | `M26-structure.png` mostra a **2ª longarina de fundo `28×52` passando DENTRO da base da quilha (`y=±560 mm`)**! | **CRÍTICO:** interferência física real na montagem! |

---

## 4. Como Engenheiro Naval Sênior (CE Cat. B) — Pontos Críticos Verificados

### Severidade CRÍTICA (Resolver ANTES de construir!)

1. **[CRÍTICO] Interface da Quilha Sem Haste — Sikaflex 4 mm sob Pré-Carga + Flange Plano × Deadrise 13°/Splay 10°:**
   - **Problema (DeepSeek):** Apertar 10× M16 a `110–130 N·m` sobre uma camada espessa de **4 mm de elastômero (Sikaflex 291i)** provoca fluência/relaxação do poliuretano ao longo dos meses → **perda de pré-carga dos parafusos**, que passam a sofrer flexão/cisalhamento cíclico e fadiga! Somado a isso, o flange plano `1380×320×16 mm` apoiado num fundo cônico com *deadrise* ~13° (para *splay* 10°) cria esforço fora do plano (*prying*) e esmagamento na borda da moldura de resina.
   - **Solução de Engenharia:** Assentar o flange sobre **cama rígida moldada de epóxi estrutural com carga (ou calço rígido G10 usinado)** com ângulo compensado para o *splay* 10° (garantindo contato rígido 100% sólido sob os parafusos!), usando o **Sikaflex 291i APENAS no sulco perimetral de vedação de 3 mm** — nunca como mola estrutural sob torque! Trocar ou validar DIN 7991 A4-70 levando em conta a redução de ~20% da cabeça escariada (ou preferir A4-80 / prisioneiros ou cabeça sextavada/Allen DIN 912 embutida se houver altura no flange/moldura).
2. **[CRÍTICO] Interferência Estrutural: 2ª Longarina de Fundo (`28×52 mm`) Cruzando a Base das Quilhas (`y = ±560 mm`):**
   - **Problema:** Em `M26-structure.png` a longarina de fundo passa diretamente onde vai a base maciça de 40 mm das quilhas e as buchas G10. Interromper a longarina sem transição rompe a continuidade longitudinal de fundo.
   - **Solução de Engenharia:** Re-posicionar as 2 longarinas de fundo para passarem **por fora/dentro da faixa dos flanges** (alinhadas exatamente sobre as 2 vigas longitudinais `40×40` das bordas da base de 40 mm entre Q4 e Q5!), mantendo 100% de continuidade longitudinal sem cruzar nenhum parafuso M16.
3. **[CRÍTICO] Vãos Reais de Longarinas de Costado (`Q7–Q8 = 1050 mm`, `Proa–Q1 = 1100 mm`) vs. `lu_max = 1000 mm` no Código ISO:**
   - **Problema:** O memorial (`escantilhoes_iso12215.py`) verificou as longarinas `30×60` com `lu_max = 1000 mm` (`FS = 1,57–1,77×`). Como o momento cresce com $l^2$, em `Q7–Q8 (1050 mm)` o FS cai para **`1,42–1,60×`** e em `Proa–Q1 (1100 mm)` cai para **`1,30–1,46×`**.
   - **Solução de Engenharia:** Recalcular em `escantilhoes_iso12215.py` com os vãos reais de cada painel (e, se necessário, incluir 1 caverna leve intermediária no pique de proa/popa ou reforçar a seção nesses dois vãos).
4. **[CRÍTICO] STIX Casco Puro = `23,0` (Margem 0,0 sobre o Mínimo CE Cat. B = 23) + Dependência da Tábua de Tempestade ($\phi_D = 98^\circ$):**
   - **Problema:** Embora o barco com compartimentos estanques (`STIX 28,0`) e *pilothouse* (`STIX 34,2`) tenha folga, o casco puro está cravado em `23,0` (qualquer ganho de peso no alto pode derrubá-lo abaixo de 23) e o $\phi_D = 98^\circ$ depende 100% de a tábua de tempestade estar instalada e travada em mar grosso.
   - **Solução de Engenharia:** Recalcular `pesos_cg.json` e `motor_naval_minuano26.py` com os pesos reais da Rev. 2.1 (`-24 kg` sem fibra interna, `-6 kg` com `RE190P` no convés/PH — que **ajuda** o $GM_T$ e o STIX! — e `+0,9 kg` do mastro alumínio Ø5½"), buscar STIX casco puro $\ge 25$ e garantir tábua de tempestade com gaxeta EPDM, trava rápida e marcação obrigatória.
5. **[CRÍTICO] Prancha de Fabricação do Leme em Ø45 mm contra Projeto em Ø50 mm:**
   - **Problema:** Risco real de usinar eixos Ø45 mm (inércia ~43% menor que Ø50 mm) com mancais para `448 kgf` em vez de `649 kgf`.
   - **Solução:** Invalidar imediatamente as pranchas antigas e reemitir `prancha_usinagem_solda_leme.png` e `suporte_motor_popa_15hp_2t.png` para **Ø50 mm, L ≈ 1780 mm, R_inf = 649 kgf e M12**.

### Severidade ALTA (Atenção Obrigatória de Engenharia)

6. **[ALTO] Abertura Livre da Retranca Limitada a `39,3°` nos Brandais Altos de Q5 (`x = 4,40 m`):**
   - **Análise:** Com os cadastes em Q5 (enflechamento em planta `50,7°`), a retranca encosta no brandal antes de 40°, limitando o rendimento em popa rasa/largo e criando risco de atrito (*chafe*) e carga lateral no brandal em rajadas ou *jibe* involuntário.
   - **Mitigação:** Avaliar se a retranca pode ser ligeiramente encurtada/ajustada ou manter luvas de proteção reforçadas + *preventer* obrigatório em popa rasa; conferir no CAD 3D o ponto exato de toque retranca × brandal.
7. **[ALTO] Mastro Alumínio Ø5½" × 3/16" (`5,81 m` sem cruzetas) — Exigência de Liga T6 Estrutural e Controle de Furos:**
   - **Análise (DeepSeek):** O cálculo de Euler (`FS = 4,44×`) é linear e não captura imperfeições geométricas, pré-tensão inicial e concentração de tensão nos furos passantes dos colares. O DeepSeek recomenda fortemente **restringir a liga a `6061-T6` ou `6005A-T6` com certificado** (descartando `6063-T6` como preferencial para CE Cat. B), evitar múltiplos furos na mesma seção e usar obrigatoriamente colares externos com *compression tubes* internos e isolamento galvânico rigoroso (EPDM/G10 + Tef-Gel/Duralac) + aterramento contra raios ($\ge 50\text{ mm}^2$ até a quilha/água).
8. **[ALTO] Pontos Locais na Nova Laminação (Retirada da Fibra Interna Cheia + `1× RE190P` no Convés):**
   - **Análise (DeepSeek + Ponderação Prática):**
     - No **interior do casco**, a retirada da camada cheia nos costados e painéis gerais está alinhada à ISO 12215-5 (compensado 10 mm puro já passa), **mas o DeepSeek alerta** que vale manter **1 camada local de `EBX300`** apenas nas duas regiões de maior carga pontual interna: **(a) zona de *slamming* no fundo da proa** (entre Q1 e Q3, se houver espaço acessível) e **(b) sobre a base de 40 mm das quilhas** (entre Q4 e Q5, que o manual já protegia com fitas/tabbing nos cantos da grelha).
     - No **convés/*pilothouse***, o DeepSeek considera `1× RE190P` (~190 g/m²) justo para áreas de tráfego pesado/ferragens — reforçando a importância de **manter obrigatoriamente** os reforços locais de `EBX300` já incluídos no Manual (piso do cockpit `1× EBX300 + 1× RE190P`, bico de proa/âncora, sapata do mastro, base dos cunhos/catracas e fitas de borda) ou subir o convés transitável para `2× RE190P` (~380 g/m²).
9. **[ALTO] Cadastes Externos Q5/Q3 e Corrosão Galvânica (A36 × Inox 316 × Alumínio):**
   - Conferir *bearing* cíclico nos 4× M12 (Q5) com buchas epóxi preenchidas nos furos do costado para evitar infiltração por micro-movimento; manter buchas/arruelas G10 e ânodos de zinco sacrificiais inspecionáveis nas quilhas.
10. **[ALTO] Sistemas CE Cat. B (Rajada 40 kt = 46° em 2 rizos, Imbornais, LiFePO4 e GLP):**
    - Confirmar no CAD se a borda do cockpit ou os imbornais submergem a 46° (usando 3º rizo antecipado, que baixa para 35,4°); garantir válvulas anti-retorno nos 4 imbornais Ø50 mm, fusível Classe T 250 A a <18 cm da bateria LiFePO4 e teste periódico do detector/solenoide GLP.

---

## 5. Plano de Ação Priorizado (Antes de Mandar Cortar a 1ª Chapa)

1. **Corrigir a geometria estrutural crítica (Engenharia):**
   - Eliminar os 4 mm de Sikaflex da zona de torque dos parafusos da quilha (trocar por cama rígida epóxi/G10 usinada com ângulo compensado para *splay* 10° × *deadrise* 13° + Sikaflex só na junta perimetral de 3 mm);
   - Realinhar as 2 longarinas de fundo `28×52` para não cruzarem a base de 40 mm das quilhas;
   - Re-rodar `escantilhoes_iso12215.py` e `motor_naval_minuano26.py` com vãos reais (`Q7–Q8 = 1050 mm`, `Proa–Q1 = 1100 mm`), pesos atualizados da Rev. 2.1 e mastro alumínio Ø5½" (`6061-T6`/`6005A-T6`).
2. **Completar e corrigir o pacote CNC (`M26-LOFT.dxf` + Nesting `2200×1600`):**
   - Aplicar booleano + *dogbones* `R=3–4 mm` nos `NOTCHES_*`; incluir recortes internos de Q1–Q6 e as 2 janelas frontais; adicionar todas as peças faltantes (convés laterais, cockpit, bancos, antepara ré PH, tábua de tempestade, roda de proa, grelha 80×100); dividir peças >2200×1600 mm em chapas com *scarf* 1:8; separar furos Ø16,5 vs Ø17,0 e adicionar gravação de CL/DWL/ID.
3. **Reemitir pranchas desatualizadas e criar pranchas faltantes de Caldeiraria/Tornearia:**
   - Reemitir `prancha_usinagem_solda_leme.png` e `suporte_motor_popa_15hp_2t.png` para **eixo Ø50 mm / 649 kgf / M12 / espelho 36 mm** + tolerâncias de bucha POM e cotas X/Y/Z em Q8;
   - Atualizar `M26-appendages.png` com ângulo chapa–flange, chanfro *full-pen* E7018, usinagem pós-solda do flange e detalhe de enchimento/CG do bulbo 460 kg;
   - Criar prancha executiva de tornearia/serralheria do **mastro alumínio Ø5½"** (sapata, pino UHMW, colares, *compression tubes*, caixa de roldanas, boca da carangueja) + **trilho 1" e plataforma dobrável**;
   - Sincronizar `M26-sailplan.png`, `M26-structure.png`, `M26-cadastes_e_fixacao_quilha.png`, `relatorio_engenharia.tex`, `M26-especificacoes_e_bom.md` e `orcamento_construcao.py` com a Rev. 2.1.


---

## 5. Re-Auditoria Final Pós-Correções (Rev. 2.2 Final — Sign-Off OpenCode + DeepSeek)

Após a implementação completa das correções de Engenharia Naval, reconstrução do pacote CNC (`M26-LOFT.dxf` + `M26-NESTING-2200x1600.dxf`), reemissão das 13 pranchas executivas e sincronização integral da documentação e PDFs, o pacote **Rev. 2.2 Final** foi submetido à **re-auditoria independente** na mesma sessão do agente **`engenheiro-naval`** (`opencode/deepseek-v4.1-flash-free`, sessão `ses_d46174ae5ffeH5OvXJDNi4idIw`, 8.513 tokens de raciocínio).

### 5.1 Evolução das Notas de Prontidão

| Dimensão Auditada | Rev. 2.0 (Antes) | Rev. 2.2 Final (Depois) | Veredito |
| :--- | :---: | :---: | :--- |
| **Prontidão CNC / Oficina** | `3,0 / 10` | **`9,0 / 10`** | **LIBERADO** para corte CNC, compra de chapas e pré-montagem |
| **Prontidão Engenharia Naval CE Cat. B** | `3,0 / 10` | **`8,0 / 10`** | ISO 12215-5/8/9 e 12217-2 atendidas; 4 ressalvas de execução/vistoria de obra abaixo |

### 5.2 Matriz de Fechamento dos 12 Pontos Críticos

| # | Ponto Crítico Anterior | Status Rev. 2.2 | Evidência / Condição de Execução |
| :---: | :--- | :---: | :--- |
| 1 | Vãos Q1/Q7–Q8 e longarinas com `lu_max = 1000` | **RESOLVIDO** | 16 frames (`Q1–Q8` + `F0–F7`); costado ≤ 950 mm e fundo ≤ 550 mm; `FS = 1,74–2,48×`. |
| 2 | Longarina `28×52` cruzando base de 40 mm | **RESOLVIDO** | Desvio para frações `0,36/0,77`; faixa `y = ±380–740 mm` 100% livre de colisão. |
| 3 | Casco 10 mm sem fibra interna + convés `RE190P` | **RESSALVA** | `t_req` máx. `9,57 mm` (margem 4,3% sem contar fibra externa/interna). Exigir espessura real do compensado ≥ 9,6 mm e rigor na laminação local `1× EBX300` em Q1–Q3 e Q4–Q5; convés com reforços locais `EBX300` aprovado. |
| 4 | Cama G10/epóxi vs. torção cônica de `5,7 mm` | **RESSALVA** | A cama de epóxi estrutural sob o G10 10 mm deve ter **espessura variável moldada in-loco** (`1,5 mm` nos cantos altos até `~7,2 mm` nos baixos com Receita 4: epóxi + 50% fibra moída + sílica, ou G10 usinado em cunha), deixando a face superior do G10 plana (`≤ 0,3/300 mm`) no plano médio de `13,7°`. |
| 5 | `M16 DIN 7991 A4-80` e corrosão galvânica A36×A4 | **RESSALVA** | `FS = 6,99×` (c/ fator 0,80) adequado; exigir **certificado de lote A4-80** na norma DIN 7991, manter buchas/arruelas isolantes G10, vedação das roscas (Tef-Gel/Sikaflex no sulco `6×6`) e ânodos Zn `2× 0,5 kg`. |
| 6 | Flange 16 mm, solda `86,3°` e faceamento | **RESOLVIDO** | Chapa `18 → 16,0±0,2 mm` faceada pós-solda, `full-pen` E7018, 100% LP/UT, `86,3°±0,5°`. Conferir o splay real do bulbo com gabarito antes de furar. |
| 7 | Massa e CG do bulbo | **RESOLVIDO** | `117 + 53 + 28 + 262 kg Pb = 460 kg/lado` (`23,1 L` de chumbo; `z_CG = -0,470 m`). |
| 8 | Leme Ø45 vs. Ø50 e cargas | **RESOLVIDO** | Prancha `M26-leme_usinagem_solda_50mm.pdf`: eixo 316L `Ø50,00 h7/h8 × 1780 mm`, `R_inf = 649 kgf`, `FS = 2,65×`, 3 aletas TIG ER316L `full-pen` + LP + retificação. |
| 9 | Espelho Q8, mancais POM e coaxialidade | **RESOLVIDO** | Espelho `36 mm (2×18)`, coaxialidade `≤ 0,05 mm`, perp. DWL `≤ 0,10 mm`, folga POM `0,40–0,60 mm` + 4 rasgos; trilho 25" XL e plataforma cotados (`M26-popa_motor_plataforma.pdf`). |
| 10 | Mastro Ø5½": liga, colares, furos e raio | **RESOLVIDO** | Liga certificada `6061-T6`/`6005A-T6`; `FS_Euler = 4,44×`; colares 316L sem furos na parede + `compression tubes Ø130×3×100 mm`; aterramento contra raios `50 mm²` (`R ≤ 1 Ω`); `preventer` obrigatório (`M26-mastro_aluminio_ferragens.pdf`). |
| 11 | Estabilidade STIX, rajada, `φ_D` e sistemas | **RESSALVA** | STIX puro `23,8` (+0,8 sobre o mínimo 23,0; `28,8` insub. / `34,8` PH); 40 kt/2 rizos = `44,4°` (`33,9°` com 3 rizos). Recalcular STIX/`φ_D` após pesagem real e prova de inclinação; manter uso obrigatório da tábua de tempestade 18 mm em mar aberto, Fusível Classe T/BMS no LiFePO4, estanqueidade do paiol GLP e 4× imbornais Ø50 mm. |
| 12 | Pacote CNC, DXF, nesting e documentos | **RESOLVIDO** | `M26-LOFT.dxf` (26 camadas, 631 entidades, 0 polilinhas abertas, booleanos + dogbones `R=4,5`) + `M26-NESTING-2200x1600.dxf` (51 chapas reais, 0 abertas) + 13 pranchas + documentos 100% sincronizados. |

### 5.3 Gates de Execução e Homologação ART (NORMAM-211/DPC)
1. **Corte CNC e Pré-Montagem:** **LIBERADO** imediatamente com `M26-NESTING-2200x1600.dxf` e `M26-LOFT.dxf`.
2. **Antes de colar/furar quilhas, montar mastro e fechar compartimentos:** (i) moldar/usinar o calço estrutural da cama G10 conforme a torção real de `5,7 mm`; (ii) arquivar certificados de lote (`6061-T6`/`6005A-T6`, `A4-80` DIN 7991, `EBX300`, `G10`, compensado ≥ 9,6 mm e laudos LP/UT); (iii) confirmar pesagem real e prova de inclinação na Fase 14.
3. **ART e Capitania dos Portos (SC):** registrar ART de projeto/construção (CREA — Engenheiro Naval) com ensaios de estanqueidade (compartimentos + paiol GLP), elétrica LiFePO4 (Classe T/BMS) e dossiê ISO 12215/12217/12216 atualizado.
