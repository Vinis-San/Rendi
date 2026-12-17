def montar(shot):
    # Piloto v3 — 16.0 s (384 quadros a 24 fps)
    # Coordenadas verificadas:
    #   Linha da água rasa em x ~ -0.15 (x < -0.15 é água azul; x > -0.15 é praia subindo suavemente)
    #   KOJIRO em x=+0.55, ang_z=-90° -> olha para -X (mar/barco)
    #   BARCO para em bx=-4.60 (proa vai até x=-2.45), z=-90° -> proa aponta para +X
    #   MUSASHI salta da proa (x=-2.75) para a água rasa livre do barco em x=-1.65 (70 cm à frente da proa!)

    # Frase 1 (0.00-4.32s = f0-104): "Como vencer a maior espada do Japão com um pedaço de remo?"
    shot(0, 54, 'P01 Kojirō desembainha a nodachi',
         (-1.55, -2.25, 1.24), (-1.25, -1.95, 1.36),
         (0.28, 0.00, 1.12), (0.25, 0.00, 1.20), 38)

    # P02: Musashi sentado no barco lascando o remo (bx vai de -6.80 a -6.10)
    shot(54, 108, 'P02 Musashi lasca o remo no barco',
         (-5.45, -1.58, 1.18), (-4.85, -1.42, 1.14),
         (-6.70, -0.05, 0.96), (-6.02, -0.05, 0.96), 42)

    # Frase 2 (4.78-10.67s = f115-256): "Em 1612, Kojirô esperava na praia com noventa centímetros de aço."
    # P03: enquadra Kojirō inteiro soltando a bainha e acompanha a bainha caindo NA ÁGUA AZUL (x=-0.45)
    shot(108, 174, 'P03 Bainha cai na água rasa',
         (-1.65, -2.55, 1.18), (-1.45, -2.25, 0.82),
         (0.05, 0.05, 0.86), (-0.25, 0.05, 0.25), 36)

    shot(174, 258, 'P04 Lâmina de noventa centímetros',
         (-1.25, -2.35, 0.96), (-1.65, -2.75, 1.28),
         (0.22, 0.00, 1.16), (0.18, 0.00, 1.24), 36)

    # Frase 3 (11.13-15.91s = f267-382): "Musashi veio de barco, lascando o remo antes de saltar na maré."
    # P05: barco desacelera até bx=-4.60 com Musashi de pé na proa (x ~ -3.15 -> -2.75)
    shot(258, 300, 'P05 Barco encosta com Musashi na proa',
         (-1.50, -3.70, 1.48), (-1.80, -3.15, 1.30),
         (-3.35, -0.05, 1.00), (-2.95, -0.05, 0.98), 35)

    # P06: Musashi salta DA PROA (x=-2.75) para FORA DO BARCO na água rasa (x=-1.65), splash real!
    shot(300, 342, 'P06 Musashi salta na maré rasa',
         (-0.60, -2.95, 1.02), (-0.75, -2.55, 0.88),
         (-2.35, 0.00, 0.82), (-1.75, 0.00, 0.68), 36)

    # P07: Confronto frente a frente — Musashi (x=-1.65) e Kojirō (x=+0.55) 100% dentro do quadro 9:16!
    # Largura visível em D=5.6m, lens=28mm -> W = 5.6 * (20.25/28) = 4.05 m (sobra 0.9m de cada lado!)
    shot(342, 384, 'P07 Frente a frente: remo x nodachi',
         (-0.55, -5.85, 1.18), (-0.55, -5.25, 1.24),
         (-0.55, 0.00, 1.04), (-0.55, 0.00, 1.08), 28)
