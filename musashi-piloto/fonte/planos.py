def montar(shot):
    # Piloto v5 — Direção Cinema / Anime (10 planos em 16.0 s = 384 quadros a 24 fps)
    # Ritmo real de anime: 1.17s a 2.75s por plano, insertos extremos de olhar e travelling de lâmina!
    # Referência de alturas dos atores:
    #   KOJIRO em x=+0.55, y=0.0, z=0.05 -> olhos em z ~ 1.69, mãos na guarda em x~0.16..0.20, z~1.05
    #   MUSASHI sentado no barco (bx~-6.5) -> olhos em z ~ 1.38, mãos lascando remo em x~bx+0.20, z~0.88
    #   MUSASHI de pé na maré (x=-1.65, z=0.01) -> olhos em z ~ 1.67

    # C01 (0.00-1.50s): EXTREME CLOSE-UP DO OLHAR DE KOJIRO (85 mm — só olhos, sobrancelhas e nariz!)
    shot(0, 36, 'C01 Olhar de Kojirō (ECU 85mm)',
         (-0.22, -0.42, 1.67), (-0.18, -0.34, 1.68),
         (0.52, -0.02, 1.68), (0.52, -0.02, 1.68), 85)

    # C02 (1.50-3.00s): TRAVELLING DA MÃO FECHADA ATÉ A PONTA DA LÂMINA DE 90 CM (65 mm)
    shot(36, 72, 'C02 Mão até a ponta da nodachi',
         (-0.18, -0.95, 1.04), (-0.78, -1.05, 1.82),
         (0.18, -0.04, 1.08), (-0.36, -0.04, 1.86), 65)

    # C03 (3.00-4.50s): MACRO TÁTIL — FACA LASCANDO A MADEIRA DO REMO (60 mm, só mãos e madeira!)
    shot(72, 108, 'C03 Macro: faca lascando o remo',
         (-5.82, -0.82, 0.96), (-5.52, -0.74, 0.94),
         (-6.22, -0.06, 0.88), (-5.92, -0.06, 0.87), 60)

    # C04 (4.50-6.00s): CLOSE BAIXO NA BAINHA MERGULHANDO NA ÁGUA AZUL (50 mm)
    shot(108, 144, 'C04 Bainha cai na água azul',
         (-1.25, -1.35, 0.62), (-1.15, -1.15, 0.34),
         (-0.25, 0.08, 0.38), (-0.48, 0.10, 0.06), 50)

    # C05 (6.00-8.00s): CONTRA-PLONGÉE HEROICO DE KOJIRO EM GUARDA (46 mm, plano americano limpo)
    shot(144, 192, 'C05 Kojirō em guarda (contra-plongée)',
         (-0.85, -1.75, 0.96), (-1.15, -1.95, 1.18),
         (0.32, 0.00, 1.32), (0.28, 0.00, 1.38), 46)

    # C06 (8.00-10.75s): CLOSE-UP 3/4 DE MUSASHI NO BARCO OLHANDO A ILHA (58 mm, peito para cima)
    shot(192, 258, 'C06 Close de Musashi no barco',
         (-4.35, -1.10, 1.38), (-3.85, -1.02, 1.40),
         (-5.45, -0.04, 1.34), (-4.95, -0.04, 1.36), 58)

    # C07 (10.75-12.25s): PROA DO BARCO CORTANDO A ÁGUA COM MUSASHI DE PÉ (42 mm — com folga acima da cabeça)
    shot(258, 294, 'C07 Proa corta a maré',
         (-1.55, -2.85, 1.14), (-1.85, -2.55, 1.22),
         (-3.15, -0.05, 1.08), (-2.85, -0.05, 1.12), 42)

    # C08 (12.25-13.58s): INSERTO BAIXO NOS PÉS BATENDO NA ÁGUA COM SPLASH (52 mm)
    shot(294, 326, 'C08 Pés pousam na água (splash)',
         (-0.85, -1.55, 0.42), (-0.75, -1.35, 0.36),
         (-1.72, 0.00, 0.22), (-1.65, 0.00, 0.16), 52)

    # C09 (13.58-14.75s): EXTREME CLOSE-UP DO OLHAR DE MUSASHI + HACHIMAKI (85 mm — espelho de C01!)
    shot(326, 354, 'C09 Olhar de Musashi + hachimaki (ECU 85mm)',
         (-0.88, -0.42, 1.66), (-0.92, -0.34, 1.67),
         (-1.62, -0.02, 1.67), (-1.62, -0.02, 1.67), 85)

    # C10 (14.75-16.00s): OTS ÉPICO FINAL — OMBRO/REMO DE MUSASHI -> KOJIRO EM GUARDA (44 mm)
    shot(354, 384, 'C10 Confronto final (OTS anime)',
         (-2.55, -1.35, 1.52), (-2.30, -1.18, 1.56),
         (0.35, 0.02, 1.28), (0.42, 0.02, 1.32), 44)
