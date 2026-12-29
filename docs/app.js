(() => {
  const TRANSLATIONS = {
    pt: {
      page_title: "Minuano 26 — Veleiro Pilothouse Open-Source (v3.0.2)",
      nav_conception: "Concepção",
      nav_gallery: "Fotos & Pranchas",
      nav_engineering: "Engenharia",
      nav_specs: "Dados & Orçamento",
      nav_downloads: "Downloads",
      nav_license: "Licença",
      hero_eyebrow: "PROJETO NAVAL OPEN-SOURCE · CE CATEGORIA B · CC BY 4.0 + MIT",
      hero_title: "Minuano 26 — Veleiro Pilothouse em Compensado Naval CNC",
      hero_lead: "Monocasco costeiro/oceânico de 7,80 m com casco 100% desenvolvível (K ≡ 0), 1,95 m de pé-direito real, quilhas duplas anti-enrosco para varar em pé na areia, mastro único de alumínio Ø5½\" sem emendas e pacote completo de planos CNC, CAD 3D, simulações CFD e manual passo a passo em Português e Inglês.",
      hero_cta_dl: "Baixar Planos & Manuais (v3.0.2)",
      hero_cta_gal: "Ver Galeria de Fotos & Pranchas",
      hero_cta_repo: "Abrir Repositório no GitHub",
      stat_loa: "LOA × Boca (T = 1,11 m)",
      stat_headroom: "Pé-direito real no Pilothouse",
      stat_stix: "ISO 12217-2 Cat. B (AVS 116,9°)",
      stat_cnc: "0 polilinhas abertas (DXF 1:1)",
      conc_tag: "CONCEPÇÃO DO PROJETO",
      conc_title: "Por que o Minuano 26 foi criado?",
      conc_sub: "Projetado para enfrentar as frentes frias, ondas curtas de 2–4 m, rajadas de 40 nós, praias de maré e redes de pesca do Atlântico Sul, oferecendo abrigo seco 360° e construção artesanal acessível para um velejador de 1,85 m / 100–110 kg.",
      conc_studied_title: "Embarcações analisadas na concepção e suas limitações",
      study_1: "<strong>Wharram Tiki 26 & 30 (Catamarãs):</strong> ótima leveza e construção simples com longarinas contínuas, mas boca larga demais para marinas/poitas, convés exposto sem cabine panorâmica, falta de pé-direito integral e alto trabalho em mastros ocos de madeira.",
      study_2: "<strong>Pop 25 (Quilhas Duplas):</strong> comprovou a praticidade das quilhas duplas de aço e lemes externos, porém sem pilothouse fechado para travessias frias, pé-direito menor, risco de infiltração em rasgos passantes no fundo e trabalho pesado se exigir fibra interna cheia.",
      study_3: "<strong>Haber 660 (Pilothouse Industrial):</strong> excelente visão 360° e arranjo interno com banheiro e cozinha, mas custo de estaleiro/importação inviável para DIY, linha d'água curta (22 pés) e caixa de bolina sujeita a areia e redes.",
      study_4: "<strong>Lagoa 25 (Cruzeiro Carangueja):</strong> ótima habitabilidade e vela carangueja de centro vélico baixo, mas exigia modernização estrutural para corte CNC em superfícies 100% desenvolvíveis, varagem anti-enrosco e sistemas CE Cat. B.",
      study_5: "<strong>Kavalier 800 (CNC Multi-Chine):</strong> documentação CNC exemplar em compensado, porém quilha única profunda (incompatível com varagem na areia) e ausência de cabine de pilotagem panorâmica.",
      conc_prop_title: "A Proposta Integrada do Minuano 26 (v3.0.2)",
      prop_1: "<strong>Carena 3-Cones 100% Desenvolvível (K ≡ 0):</strong> 0,000 mm de empenamento em compensado naval 10 mm sobre 16 frames (vão máx. 950 mm) e longarinas contínuas desviadas das quilhas.",
      prop_2: "<strong>Laminação Prática de Oficina:</strong> externo 100% biaxial ±45° EBX300 (sem manta CSM), interior sem tecido cheio (filetes R=20 + fitas EBX300 + 3× epóxi) e convés/cabine em 1× RE190P.",
      prop_3: "<strong>Quilhas Duplas Sem Rasgo no Fundo:</strong> fundo 100% fechado, chapas A36 20 mm + bulbos 32° em tarugo maciço de aço SAE 1020 Ø180×1350 (217 kg + chapa h=720 mm = 810 kg par, ZERO chumbo), apoiadas em cama rígida G10 10 mm moldada in-loco + sulco perimetral Sikaflex 6×6 mm.",
      prop_4: "<strong>Popa Fechada Zero-Furo & Mastro Alumínio Ø5½\":</strong> lemes duplos externos Ø1¾\" (44,45→32 mm) + opções madeira B/C, motor 15 HP 25\" XL em trilho vertical, plataforma dobrável e tubo único sem costura 6061-T6/6005A-T6 com 5 cabos livres para aros.",
      prop_5: "<strong>Conformidade Real CE Cat. B:</strong> validado por hidrostática trim livre, ISO 12217-2, ISO 12215-5/8/9, XFOIL 6.99, VPP e CFD 3D OpenFOAM RANS.",
      gal_tag: "GALERIA VISUAL 1:1 & PRANCHAS",
      gal_title: "Fotos em Escala Real, Pranchas Executivas e Simulações CFD",
      gal_sub: "Clique em qualquer imagem para abrir em tela cheia. Use os filtros para alternar entre renders 1:1, pranchas de oficina e resultados numéricos.",
      flt_all: "Tudo (18)",
      flt_ext: "Exterior & Varagem",
      flt_int: "Interior 1:1",
      flt_drw: "Pranchas & CNC",
      flt_cfd: "Estabilidade & CFD",
      g0_t: "Navegando em Cruzeiro", g0_d: "Vela carangueja 34,44 m², pilothouse panorâmico e proa seca.",
      g1_t: "Varagem em Pé na Areia (Popa 1:1)", g1_d: "Quilhas duplas 100% aço 810 kg, lemes externos Ø1¾\"→Ø32, motor 25\" XL e escala 1,85 m.",
      g2_t: "Vista 3/4 Proa em Seco", g2_d: "Casco double-chine 3-cones (K ≡ 0), gurupés fixo e ataque 32° anti-enrosco.",
      g3_t: "Interior Real 1:1 (Pé-Direito 1,95 m)", g3_d: "Tripulante de 1,85 m em pé, banheiro + cozinha BB e salão aberto EB.",
      g4_t: "Modelo CAD 3D Paramétrico", g4_d: "Perfil completo na linha d'água (FreeCAD + STEP universal).",
      g5_t: "Prancha M26-HL — Plano de Linhas", g5_d: "Perfil, Half-Breadth e Body Plan da carena desenvolvível em mm.",
      g6_t: "Prancha M26-sailplan — Plano Vélico", g6_d: "Mastro tubo único alumínio Ø5½\", 5 cabos sem cruzetas e Lead 9,34%.",
      g7_t: "Prancha M26-LO_Color — Arranjo Geral", g7_d: "Planta e corte cotados com distribuição de tanques e LiFePO4 a estibordo.",
      g8_t: "Prancha M26-structure — 16 Frames", g8_d: "Vão máx. 950 mm e longarinas de fundo desviadas da zona das quilhas.",
      g9_t: "Prancha M26-appendages — Quilhas & Lemes", g9_d: "Solda 86,3°, flange faceado 16 mm, cama rígida G10 chapa h=720 mm e tarugo maciço aço Ø180×1350 (810 kg).",
      g10_t: "Prancha M26-mastro_aluminio_ferragens", g10_d: "Sapata 316L, pino UHMW, colares + compression tubes e cabo de raio 50 mm².",
      g11_t: "OpenFOAM RANS 3D (5,5 & 6,5 kt)", g11_d: "Pressão Cp e velocidade |U|/V0 sobre casco, quilhas e lemes (103k células).",
      g12_t: "Curvas de Estabilidade GZ (0°–180°)", g12_d: "Trim livre: GM_T = 0,891 m, AVS = 116,9° (casco) / 180° (pilothouse).",
      g13_t: "Diagrama Polar VPP (Acoplado ao CFD)", g13_d: "Previsão de velocidade de 6 a 28 nós com 3 estágios de rizo (até 7,52 kt).",
      g14_t: "Prancha M26-quilha_corte_e_tarugo", g14_d: "Corte 6 vértices conformado aos cones de proa/popa + tornearia do tarugo Ø180×1.350 (218 kg).",
      g15_t: "Prancha M26-leme_corte_4pranchas_15mm", g15_d: "Corte das 4 pranchas 15 mm, eixo Ø1¾\"→Ø32 100% interno, espinha 316L e NACA 0015 puro.",
      g16_t: "Prancha M26-leme_opcoes_madeira_B_C", g16_d: "Alternativas 100% madeira/fibra: Opção B (skeg arredondado 0° + 4 costuras \"X\" Dyneema Ø5 mm) ou Opção C (Pintle & Gudgeon 6 mm).",
      g17_t: "Prancha M26-leme_opcaoB_skeg_corte_tabuas", g17_d: "Corte das 18 peças 15 mm da Opção B (cadaste 100 mm, base nivelada z=-290, colagem pós 3× EBX300 e nesting em 2 chapas).",
      eng_tag: "ENGENHARIA NAVAL & CONSTRUTIBILIDADE",
      eng_title: "6 Pilares Técnicos Auditados para Construção Real",
      eng_sub: "Cada detalhe de marcenaria, laminação, caldeiraria, tornearia e mastreação foi revisado para eliminar dúvidas na oficina e atender à Categoria CE B.",
      c1_t: "Casco 3-Cones 100% Desenvolvível (K ≡ 0)",
      c1_d: "Empenamento geométrico de 0,000 mm e raios mínimos entre 2,68 m e 8,08 m. Compensado naval 10 mm dobra a frio sobre 16 frames (vão máx. 950 mm nos costados / 550 mm no fundo) sem calor ou cortes de alívio.",
      c2_t: "Quilhas Duplas Sem Rasgo + Cama G10 Moldada",
      c2_d: "Fundo 100% estanque sem fenda passante. Chapas A36 20 mm soldadas a 86,3° em flanges faceados de 16 mm, apoiadas em cama rígida G10 10 mm moldada in-loco (1,5→7,2 mm em Receita 4 compensando 5,7 mm de torção cônica) + 10× M16 A4-80 (FS = 6,88×).",
      c3_t: "Laminação Prática Sem Manta CSM",
      c3_d: "Casco externo 100% em biaxial ±45° EBX300 (3× fundo, 5× quilhas, 2× costados + peel-ply). Interior sem pano cheio — apenas filetes R=20 + fitas EBX300 + 3× epóxi (reforço local apenas Q1–Q3 e Q4–Q5). Convés e cabine em 1× RE190P.",
      c4_t: "Mastro Tubo Único de Alumínio Ø5½\"",
      c4_d: "Peça única sem emendas de 8,30 m (139,7×4,76 mm, 45,2 kg) em liga certificada 6061-T6 ou 6005A-T6 (FS Euler = 4,44×). Colares bipartidos 316L sobre compression tubes internos (zero furos na parede), 5 cabos sem cruzetas e aterramento contra raios 50 mm².",
      c5_t: "Popa Fechada 36 mm & Lemes Ø1¾\"→Ø32 (+ Opções Madeira)",
      c5_d: "Zero furos abaixo da linha d'água. Lemes externos NACA 0015 em eixos 316L Ø1¾\" (44,45→32 mm, FS = 1,81× a 10 kt) — mais opções 100% madeira em Dyneema ou Pintle & Gudgeon, mancais POM com folga marinha 0,40–0,60 mm, tie-bar M12, trilho vertical p/ motor 15 HP 25\" XL e plataforma dobrável 2 níveis.",
      c6_t: "Pacote CNC Pronto (0 Polilinhas Abertas)",
      c6_d: "M26-LOFT.dxf (26 camadas padronizadas, booleanos + dogbones R=4,5 mm, 631 entidades) e M26-NESTING-2200x1600.dxf com 51 chapas reais já fatiadas com scarf 1:8, além de 17 pranchas executivas de marcenaria, caldeiraria e tornearia.",
      spec_tag: "FICHA TÉCNICA, DESEMPENHO & ORÇAMENTO",
      spec_title: "Números Reais Auditados (Versão 3.0.2)",
      spec_sub: "Todos os valores abaixo são reproduzíveis diretamente pelos motores em Python, XFOIL e OpenFOAM incluídos no repositório.",
      tb1_h: "Dimensões, Pesos e Velas",
      t_loa: "LOA (casco / com gurupés)",
      t_lwl: "LWL / Boca Máxima / BWL",
      t_draft: "Calado (casco / total)",
      t_disp: "Deslocamento (Leve / Cruzeiro / Máx.)",
      t_ballast: "Lastro 100% Aço (2× 405 kg, h=720 + Ø180×1350)",
      t_sail: "Área Vélica Contravento (Mestra + Buja)",
      t_head: "Pé-Direito Real (Pilothouse / Banheiro)",
      tb2_h: "Estabilidade ISO 12217-2 & OpenFOAM CFD 3D",
      t_gmt: "Altura Metacêntrica Efetiva (GM_T)",
      t_avs: "AVS (Casco puro / c/ Pilothouse)",
      t_stix: "STIX Real Cat. B (mín. 23,0)",
      t_gust: "Rajada 40 kt (2 rizos / 3 rizos)",
      t_cfd55: "OpenFOAM 3D @ 5,5 kt (potência eixo)",
      t_cfd65: "OpenFOAM 3D @ 6,5 kt (potência eixo)",
      t_vpp: "VPP Velocidade Máxima (14 / 28 kt)",
      tb3_h: "Orçamento DIY Estimado (Brasil 2026 · ~775 h)",
      t_b1: "1. Casco e Estrutura (51 chapas + EBX300/Epóxi)",
      t_b2: "2. Apêndices, G10, Lemes Ø1¾\", Vidros & Pintura",
      t_b3: "3. Mastro Alumínio Ø5½\", 5 Cabos & Velas",
      t_b4: "4. Motor 15 HP 25\" XL, LiFePO4, GLP & Interior",
      t_tot1: "Cenário 1 — Ultra-DIY",
      t_tot2: "Cenário 2 — Enxuto Novo (Referência)",
      t_tot3: "Cenário 3 — Completo (c/ Gennaker)",
      dl_tag: "CENTRAL DE DOWNLOADS OPEN-SOURCE (VERSÃO 3.0.2)",
      dl_title: "Tudo o que Você Precisa para Estudar, Simular e Construir",
      dl_sub: "Todos os documentos, desenhos executivos, arquivos CNC 1:1, modelos CAD 3D, orçamento e casos de simulação estão disponíveis gratuitamente neste repositório.",
      d1_t: "01. Relatório de Engenharia Naval (PDF)",
      d1_d: "31 páginas com Prefácio comparativo, hidrostática trim livre, ISO 12217-2 STIX, escantilhões ISO 12215-5/8/9, XFOIL, VPP, OpenFOAM CFD 3D e 17 pranchas.",
      d2_t: "02. Manual do Construtor Passo a Passo (PDF)",
      d2_d: "40–41 páginas da Fase 0 à Fase 14: receitas de epóxi, 16 frames, scarf 1:8, cama rígida G10 moldada in-loco, caldeiraria, mastro Ø5½\" e prova de inclinação.",
      d3_t: "03. Pranchas Executivas, CNC DXF & CAD 3D",
      d3_d: "17 pranchas PDF/PNG, M26-LOFT.dxf, M26-NESTING-2200x1600.dxf (51 chapas, 0 abertas), tabela de cotas CSV, FreeCAD (.FCStd), STEP e STLs 3D.",
      d4_t: "04. Orçamento, BOM & Fornecedores",
      d4_d: "Lista de materiais unificada, planilha de orçamento em 3 cenários (CSV/JSON/MD), gráfico de fluxo de caixa e guia de cotação do mastro Ø5½\".",
      d5_t: "05. Arquivos de Simulação (OpenFOAM, XFOIL, Sailcut)",
      d5_d: "Casos nativos prontos para abrir e re-executar no OpenFOAM, ParaView, XFOIL, Sailcut CAD, FreeCAD e motores navais em Python.",
      d6_t: "06. Auditoria Independente & Licença Aberta",
      d6_d: "Histórico completo da auditoria de engenharia naval e oficina (3,0 → 9,0/10 CNC) e termos de uso livre, modificação e compartilhamento.",
      lic_tag: "LICENÇA ABERTA & COMUNIDADE",
      lic_title: "Livre para Usar, Construir, Modificar e Compartilhar",
      lic_desc: "O projeto <strong>Minuano 26</strong> é publicado sob licença aberta dupla: os planos construtivos, modelos CAD 3D, arquivos CNC DXF, manuais, relatórios e imagens seguem a licença <strong>Creative Commons Atribuição 4.0 Internacional (CC BY 4.0)</strong>, enquanto os scripts de engenharia (Python, OpenFOAM, XFOIL) e esta página seguem a <strong>Licença MIT</strong>. Você tem liberdade total para baixar, construir seu barco, adaptar o projeto, publicar melhorias e compartilhar — bastando dar o crédito ao projeto original e indicar eventuais modificações.",
      lic_warn: "<strong>Aviso de Engenharia e Segurança Naval:</strong> Os planos e cálculos são fornecidos \"no estado em que se encontram\" (AS IS), sem garantias implícitas. O construtor é responsável pela qualidade dos materiais, soldas (LP/UT), prova de inclinação e pela regularização legal da embarcação — incluindo revisão formal e emissão de ART por Engenheiro Naval (CREA / NORMAM-211 no Brasil ou conformidade CE RCD aplicável) antes de iniciar a obra e navegar em mar aberto.",
      lic_btn: "Ler Texto Completo da Licença (LICENSE)",
      footer_left: "Projeto Open-Source Minuano 26 (Versão 3.0.2) — CC BY 4.0 & MIT."
    },
    en: {
      page_title: "Minuano 26 — Open-Source Pilothouse Sailboat (v3.0.2)",
      nav_conception: "Conception",
      nav_gallery: "Photos & Plans",
      nav_engineering: "Engineering",
      nav_specs: "Specs & Budget",
      nav_downloads: "Downloads",
      nav_license: "License",
      hero_eyebrow: "OPEN-SOURCE NAVAL DESIGN · CE CATEGORY B · CC BY 4.0 + MIT",
      hero_title: "Minuano 26 — CNC Marine-Plywood Pilothouse Sailboat",
      hero_lead: "7.80 m offshore coastal monohull with a 100% developable 3-cone hull (K ≡ 0), true 1.95 m standing headroom, slotless twin bilge keels for upright beaching, seamless Ø5½\" aluminum mast, and a complete package of 1:1 CNC plans, 3D CAD, OpenFOAM CFD simulations, and bilingual step-by-step manuals (EN/PT).",
      hero_cta_dl: "Download Plans & Manuals (v3.0.2)",
      hero_cta_gal: "Explore Photos & Drawings",
      hero_cta_repo: "Open GitHub Repository",
      stat_loa: "LOA × Beam (T = 1.11 m)",
      stat_headroom: "True Pilothouse Headroom",
      stat_stix: "ISO 12217-2 Cat. B (AVS 116.9°)",
      stat_cnc: "0 open polylines (1:1 DXF)",
      conc_tag: "DESIGN CONCEPTION",
      conc_title: "Why Was the Minuano 26 Created?",
      conc_sub: "Engineered for South Atlantic cold fronts, steep 2–4 m seas, 40-knot gusts, tidal beaches, and artisanal fishing nets — delivering dry 360° shelter and economical DIY CNC construction for a 1.85 m, 100–110 kg sailor.",
      conc_studied_title: "Vessels Analyzed During Conception & Their Trade-Offs",
      study_1: "<strong>Wharram Tiki 26 & 30 (Catamarans):</strong> outstanding lightness and simple continuous-stringer construction, yet excessive beam for marinas/moorings, exposed helm without a closed pilothouse, limited continuous headroom, and heavy woodworking for hollow timber masts.",
      study_2: "<strong>Pop 25 (Twin Bilge Keels):</strong> proved the ruggedness of flat steel twin keels and external rudders, yet lacks an enclosed pilothouse for cold passages, has lower headroom, risks leakage with through-hull keel slots, and adds heavy labor if full internal cloth is required.",
      study_3: "<strong>Haber 660 (Production Pilothouse):</strong> benchmark 360° shelter and enclosed head/galley layout, but prohibitive molded-fiberglass cost for DIY builders, short 22-foot waterline, and a centerboard trunk vulnerable to sand and nets.",
      study_4: "<strong>Lagoa 25 (Gaff Coastal Cruiser):</strong> proven cabin comfort and low-effort gaff rig, yet required structural modernization for zero-warp CNC developable panels, dedicated anti-snag beaching keels, and current CE Category B systems.",
      study_5: "<strong>Kavalier 800 (CNC Multi-Chine):</strong> exemplary CNC plywood documentation, but uses a deep single fin keel incompatible with upright beaching and lacks an enclosed panoramic pilothouse.",
      conc_prop_title: "The Integrated Minuano 26 Proposal (v3.0.2)",
      prop_1: "<strong>100% Developable 3-Cone Hull (K ≡ 0):</strong> 0.000 mm warp in uniform 10 mm marine plywood over 16 structural frames (950 mm max. span) and continuous stringers routed clear of the keels.",
      prop_2: "<strong>Builder-Friendly Lamination:</strong> 100% external stitched biaxial ±45° EBX300 (no CSM mat), zero full internal cloth (R=20 fillets + EBX300 corner tapes + 3× neat epoxy), and lightweight 1× RE190P on deck/pilothouse.",
      prop_3: "<strong>Slotless Twin Bilge Keels:</strong> 100% sealed hull bottom, 20 mm A36 steel blades + 32° bulbs turned from solid SAE 1020 steel billets Ø180×1350 (217 kg + h=720 mm blade = 810 kg pair, ZERO lead), mounted on cast-in-place 10 mm G10 rigid beds + external 6×6 mm Sikaflex groove.",
      prop_4: "<strong>Zero-Hole Transom & Seamless Ø5½\" Aluminum Mast:</strong> external Ø1¾\" (44.45→32 mm) twin rudders + wood options B/C, vertical 15 HP 25\" XL outboard rail, 2-level folding platform, and unjointed 6061-T6/6005A-T6 mast with a spreaderless 5-stay rig.",
      prop_5: "<strong>Verified CE Category B Compliance:</strong> validated by 3D free-trim hydrostatics, ISO 12217-2 STIX, ISO 12215-5/8/9, XFOIL 6.99, CFD-coupled VPP, and OpenFOAM 3D RANS.",
      gal_tag: "1:1 VISUAL GALLERY & SHOP DRAWINGS",
      gal_title: "Photorealistic Renders, Executive Plates, and CFD Results",
      gal_sub: "Click any image to open full-screen. Filter between 1:1 renders, executive workshop drawings, and numerical simulation plots.",
      flt_all: "All (18)",
      flt_ext: "Exterior & Beaching",
      flt_int: "1:1 Interior",
      flt_drw: "Drawings & CNC",
      flt_cfd: "Stability & CFD",
      g0_t: "Cruising Under Sail", g0_d: "34.44 m² gaff sloop rig, 360° pilothouse, and dry bow.",
      g1_t: "Upright Beaching (1:1 Stern View)", g1_d: "810 kg solid-steel twin keels, external Ø1¾\"→Ø32 rudders, 25\" XL outboard, 1.85 m scale figure.",
      g2_t: "Dry 3/4 Bow View", g2_d: "3-cone developable double-chine hull (K ≡ 0), fixed bowsprit, 32° anti-snag keels.",
      g3_t: "True 1:1 Interior (1.95 m Headroom)", g3_d: "1.85 m sailor standing upright, enclosed head & galley to port, open saloon to starboard.",
      g4_t: "Parametric 3D CAD Model", g4_d: "Complete waterline side profile (native FreeCAD + universal STEP).",
      g5_t: "Drawing M26-HL — Lines Plan", g5_d: "Profile, Half-Breadth, and Body Plan of the developable hull (mm).",
      g6_t: "Drawing M26-sailplan — Sail Plan", g6_d: "Seamless Ø5½\" aluminum mast, spreaderless 5-stay rig, and 9.34% Lead.",
      g7_t: "Drawing M26-LO_Color — General Arrangement", g7_d: "Dimensioned layout with starboard water tank and LiFePO4 balancing transverse trim.",
      g8_t: "Drawing M26-structure — 16 Frames", g8_d: "950 mm max. span and bottom stringers routed cleanly clear of keel pads.",
      g9_t: "Drawing M26-appendages — Keels & Rudders", g9_d: "86.3° weld, face-machined 16 mm flange, G10 rigid bed, h=720 mm blade, and solid turned steel billet Ø180×1350 (810 kg).",
      g10_t: "Drawing M26-mastro_aluminio_ferragens", g10_d: "316L step, UHMW plug, split collars + compression tubes, and 50 mm² lightning ground.",
      g11_t: "OpenFOAM 3D RANS CFD (5.5 & 6.5 kt)", g11_d: "Pressure Cp and velocity |U|/V0 across hull, keels, and rudders (103k cells).",
      g12_t: "GZ Static Stability Curves (0°–180°)", g12_d: "Free-trim: GM_T = 0.891 m, AVS = 116.9° (bare hull) / 180° (pilothouse).",
      g13_t: "CFD-Coupled VPP Polar Diagram", g13_d: "Predicted speeds from 6 to 28 knots with 3 reef stages (up to 7.52 kt).",
      g14_t: "Drawing M26-quilha_corte_e_tarugo", g14_d: "6-vertex CNC blade cut conforming to bow/stern cones + solid SAE 1020 billet Ø180×1,350 (218 kg).",
      g15_t: "Drawing M26-leme_corte_4pranchas_15mm", g15_d: "Four 15 mm plywood planks cutting layout, internal Ø1¾\"→Ø32 shaft, 316L spine, and pure NACA 0015.",
      g16_t: "Drawing M26-leme_opcoes_madeira_B_C", g16_d: "Optional shaft-free wood/glass rudders: Option B (0° rounded skeg + 4 Ø5 mm Dyneema figure-8 lacings) or Option C (6 mm Pintle & Gudgeon).",
      g17_t: "Drawing M26-leme_opcaoB_skeg_corte_tabuas", g17_d: "Option B 15 mm plywood cut list (100 mm transom post, flush bottom z=-290, post-3× EBX300 bonding & real 2-sheet nesting).",
      eng_tag: "NAVAL ARCHITECTURE & BUILDABILITY",
      eng_title: "6 Audited Engineering Pillars Built for the Real Workshop",
      eng_sub: "Every woodworking, composite, welding, machining, and rigging detail has been audited to remove guesswork in the shop and satisfy CE Category B.",
      c1_t: "100% Developable 3-Cone Hull (K ≡ 0)",
      c1_d: "0.000 mm geometric warp with minimum bend radii from 2.68 m to 8.08 m. Uniform 10 mm marine plywood bends cold over 16 frames (950 mm topside / 550 mm bottom max. span) without steaming or kerfs.",
      c2_t: "Slotless Twin Keels + Cast-in-Place G10 Bed",
      c2_d: "100% watertight hull bottom with zero through-hull keel slots. 20 mm A36 blades welded at 86.3° to face-machined 16 mm flanges, seated on cast-in-place 10 mm G10 beds (1.5→7.2 mm Recipe 4 absorbing the 5.7 mm conical twist) + 10× M16 A4-80 (FS = 6.88×).",
      c3_t: "Mat-Free Builder-Friendly Lamination",
      c3_d: "100% stitched ±45° biaxial EBX300 externally (3× bottom, 5× keels, 2× topsides + peel-ply). Zero full internal cloth — only R=20 fillets + EBX300 corner tapes + 3× neat epoxy (local reinforcement solely Q1–Q3 & Q4–Q5). Deck/PH in 1× RE190P.",
      c4_t: "Single-Piece Seamless Ø5½\" Aluminum Mast",
      c4_d: "Unjointed 8.30 m tube (139.7×4.76 mm, 45.2 kg) in certified 6061-T6 or 6005A-T6 alloy (Euler FS = 4.44×). Split 316L collars clamped over internal compression tubes (zero wall holes), 5 spreaderless stays, and 50 mm² lightning ground.",
      c5_t: "Sealed 36 mm Transom & Ø1¾\"→Ø32 Rudders (+ Wood Options)",
      c5_d: "Zero underwater hull penetrations. External NACA 0015 rudders on 316L Ø1¾\" (44.45→32 mm, FS = 1.81× at 10 kt) stocks — plus shaft-free wood Dyneema or Pintle & Gudgeon options, POM bearings with 0.40–0.60 mm marine clearance, M12 tie-bar, 15 HP 25\" XL vertical rail, and 2-level folding platform.",
      c6_t: "Production-Ready CNC Package (0 Open Polylines)",
      c6_d: "M26-LOFT.dxf (26 standardized layers, boolean notches + R=4.5 mm dogbones, 631 entities) and M26-NESTING-2200x1600.dxf packed onto 51 real sheets with 1:8 scarfs, plus 17 executive woodworking, welding, and machining drawings.",
      spec_tag: "TECHNICAL SPECS, PERFORMANCE & BUDGET",
      spec_title: "Audited Engineering Numbers (Version 3.0.2)",
      spec_sub: "Every value below can be reproduced directly using the Python, XFOIL, and OpenFOAM simulation files included in this repository.",
      tb1_h: "Dimensions, Weights & Sail Plan",
      t_loa: "LOA (hull / with bowsprit)",
      t_lwl: "LWL / Max Beam / BWL",
      t_draft: "Draft (hull / total)",
      t_disp: "Displacement (Light / Cruise / Max)",
      t_ballast: "100% Steel Ballast (2× 405 kg, h=720 + Ø180×1350)",
      t_sail: "Upwind Sail Area (Main + Jib)",
      t_head: "Standing Headroom (Pilothouse / Head)",
      tb2_h: "ISO 12217-2 Stability & OpenFOAM 3D CFD",
      t_gmt: "Effective Metacentric Height (GM_T)",
      t_avs: "AVS (Bare hull / with Pilothouse)",
      t_stix: "Real Cat. B STIX (min. 23.0)",
      t_gust: "40 kt Gust Heel (2 reefs / 3 reefs)",
      t_cfd55: "OpenFOAM 3D @ 5.5 kt (shaft power)",
      t_cfd65: "OpenFOAM 3D @ 6.5 kt (shaft power)",
      t_vpp: "VPP Max Speed (14 / 28 kt TWS)",
      tb3_h: "Estimated DIY Budget (Brazil 2026 · ~775 h)",
      t_b1: "1. Hull & Structure (51 sheets + EBX300/Epoxy)",
      t_b2: "2. Appendages, G10, Ø1¾\" Rudders, Glazing & Paint",
      t_b3: "3. Ø5½\" Aluminum Mast, 5 Stays & Sails",
      t_b4: "4. 15 HP 25\" XL Outboard, LiFePO4, LPG & Interior",
      t_tot1: "Scenario 1 — Ultra-DIY",
      t_tot2: "Scenario 2 — Lean New (Baseline)",
      t_tot3: "Scenario 3 — Complete (w/ Gennaker)",
      dl_tag: "OPEN-SOURCE DOWNLOAD HUB (VERSION 3.0.2)",
      dl_title: "Everything You Need to Study, Simulate, and Build",
      dl_sub: "All engineering reports, step-by-step manuals, 1:1 CNC cutting files, 3D CAD models, budgets, and native simulation setups are freely available in this repository.",
      d1_t: "01. Naval Engineering Report (PDF)",
      d1_d: "31 pages covering the comparative Preface, free-trim hydrostatics, ISO 12217-2 STIX, ISO 12215-5/8/9 scantlings, XFOIL, VPP, OpenFOAM 3D CFD, and all 17 plates.",
      d2_t: "02. Step-by-Step Builder's Manual (PDF)",
      d2_d: "40–41 pages from Phase 0 to Phase 14: epoxy recipes, 16 frames, 1:8 scarfs, cast-in-place G10 keel bed, steel fabrication, Ø5½\" mast, and inclining test.",
      d3_t: "03. Executive Drawings, 1:1 CNC DXF & 3D CAD",
      d3_d: "17 PDF/PNG drawings, M26-LOFT.dxf, M26-NESTING-2200x1600.dxf (51 sheets, 0 open polylines), CSV offsets, native FreeCAD (.FCStd), STEP, and 3D STLs.",
      d4_t: "04. Budget, BOM & Supplier Guides",
      d4_d: "Unified bill of materials, 3-scenario construction budget (CSV/JSON/MD), cash-flow chart, and Ø5½\" aluminum mast RFQ guide.",
      d5_t: "05. Native Simulation Files (OpenFOAM, XFOIL, Sailcut)",
      d5_d: "Ready-to-open project inputs for OpenFOAM, ParaView, XFOIL, Sailcut CAD, FreeCAD, and Python naval architecture engines.",
      d6_t: "06. Independent Audit & Open License",
      d6_d: "Complete naval engineering & CNC workshop audit trail (3.0 → 9.0/10 CNC) and open-source terms to use, build, modify, and share.",
      lic_tag: "OPEN LICENSE & COMMUNITY",
      lic_title: "Free to Use, Build, Modify, and Share",
      lic_desc: "The <strong>Minuano 26</strong> is released under a permissive dual open license: all boat plans, 3D CAD models, CNC DXF files, manuals, engineering reports, and media are licensed under <strong>Creative Commons Attribution 4.0 International (CC BY 4.0)</strong>, while engineering scripts (Python, OpenFOAM, XFOIL) and this website are under the <strong>MIT License</strong>. You are free to download, build, modify, adapt, and share — even commercially — with attribution and an indication of any changes made.",
      lic_warn: "<strong>Maritime Engineering & Safety Disclaimer:</strong> All plans and calculations are provided \"AS IS\", without warranty of any kind. Builders are solely responsible for material quality, certified welding (PT/UT), inclining tests, and compliance with applicable maritime regulations — including formal Naval Architect sign-off (e.g., CREA ART / NORMAM-211 or CE RCD conformity) prior to construction and offshore navigation.",
      lic_btn: "Read Full License Text (LICENSE)",
      footer_left: "Minuano 26 Open-Source Sailboat Project (Version 3.0.2) — CC BY 4.0 & MIT."
    }
  };

  // Resolve repo links automatically on GitHub Pages (*.github.io/<repo>/) vs local
  function resolveRepoLinks() {
    const host = window.location.hostname || "";
    const parts = window.location.pathname.split("/").filter(Boolean);
    const isGhPages = host.endsWith(".github.io") && parts.length >= 1;
    if (!isGhPages) return;
    const owner = host.replace(".github.io", "");
    const repo = parts[0];
    const base = `https://github.com/${owner}/${repo}`;
    document.querySelectorAll("[data-repo-blob]").forEach((el) => {
      const p = el.getAttribute("data-repo-blob");
      el.setAttribute("href", `${base}/blob/main/${p}`);
      el.setAttribute("target", "_blank");
      el.setAttribute("rel", "noopener noreferrer");
    });
    document.querySelectorAll("[data-repo-tree]").forEach((el) => {
      const p = el.getAttribute("data-repo-tree");
      el.setAttribute("href", p ? `${base}/tree/main/${p}` : base);
      el.setAttribute("target", "_blank");
      el.setAttribute("rel", "noopener noreferrer");
    });
  }

  let currentLang = "pt";
  function applyLang(lang) {
    currentLang = lang === "en" ? "en" : "pt";
    const dict = TRANSLATIONS[currentLang];
    document.documentElement.lang = currentLang === "en" ? "en" : "pt-BR";
    document.title = dict.page_title;
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (dict[key] !== undefined) el.innerHTML = dict[key];
    });
    document.querySelectorAll(".lang-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.lang === currentLang);
    });
    try { localStorage.setItem("m26_lang", currentLang); } catch (_) {}
  }

  // Initial language detection: ?lang=en|pt -> localStorage -> browser lang -> pt
  const urlLang = new URLSearchParams(window.location.search).get("lang");
  let saved = null;
  try { saved = localStorage.getItem("m26_lang"); } catch (_) {}
  const browserEn = (navigator.language || "").toLowerCase().startsWith("en");
  applyLang(urlLang || saved || (browserEn ? "en" : "pt"));

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => applyLang(btn.dataset.lang));
  });

  // Gallery Filtering & Lightbox
  const items = Array.from(document.querySelectorAll(".gallery-item"));
  const filterBtns = Array.from(document.querySelectorAll(".filter-btn"));
  let visibleItems = items.slice();
  let lbIdx = 0;

  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const cat = btn.dataset.filter;
      filterBtns.forEach((b) => b.classList.toggle("active", b === btn));
      items.forEach((it) => {
        const show = cat === "all" || it.dataset.cat === cat;
        it.classList.toggle("hidden", !show);
      });
      visibleItems = items.filter((it) => !it.classList.contains("hidden"));
    });
  });

  const lb = document.getElementById("lightbox");
  const lbImg = document.getElementById("lb-img");
  const lbCap = document.getElementById("lb-cap");

  function openLb(item) {
    lbIdx = visibleItems.indexOf(item);
    if (lbIdx < 0) lbIdx = 0;
    renderLb();
    lb.classList.add("open");
    document.body.style.overflow = "hidden";
  }
  function renderLb() {
    const it = visibleItems[lbIdx];
    if (!it) return;
    const img = it.querySelector("img");
    const cap = it.querySelector("figcaption");
    lbImg.src = img.src;
    lbImg.alt = img.alt;
    lbCap.innerHTML = cap ? cap.innerHTML : "";
  }
  function closeLb() {
    lb.classList.remove("open");
    document.body.style.overflow = "";
  }

  items.forEach((it) => it.addEventListener("click", () => openLb(it)));
  document.getElementById("lb-close").addEventListener("click", closeLb);
  document.getElementById("lb-prev").addEventListener("click", () => {
    lbIdx = (lbIdx - 1 + visibleItems.length) % visibleItems.length;
    renderLb();
  });
  document.getElementById("lb-next").addEventListener("click", () => {
    lbIdx = (lbIdx + 1) % visibleItems.length;
    renderLb();
  });
  lb.addEventListener("click", (e) => { if (e.target === lb) closeLb(); });
  document.addEventListener("keydown", (e) => {
    if (!lb.classList.contains("open")) return;
    if (e.key === "Escape") closeLb();
    if (e.key === "ArrowLeft") document.getElementById("lb-prev").click();
    if (e.key === "ArrowRight") document.getElementById("lb-next").click();
  });

  resolveRepoLinks();
})();
