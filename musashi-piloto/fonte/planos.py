def montar(shot):
    # Piloto v2 — 16.0 s (384 quadros a 24 fps) sincronizado a piloto_voz.timestamps.json
    # Convenção verificada: frente local dos atores = -Y
    #   KOJIRO em x=+0.80, ang_z=-90° -> olha para -X (mar/barco)
    #   MUSASHI no barco/praia em -X, ang_z=+90° -> olha para +X (praia/Kojirō)
    #   BARCO com z=-90° -> proa aponta para +X (rumo à praia)

    # Frase 1 (0.00-4.32s = f0-104): "Como vencer a maior espada do Japão com um pedaço de remo?"
    shot(0, 54, 'P01 Kojirō desembainha a nodachi',
         (-1.45, -2.25, 1.24), (-1.15, -1.95, 1.36),
         (0.45, 0.00, 1.12), (0.42, 0.00, 1.20), 38)

    # P02: câmera 3/4 frontal-direita acompanhando Musashi no barco (bx vai de -6.80 a -6.05)
    shot(54, 108, 'P02 Musashi lasca o remo no barco',
         (-5.45, -1.55, 1.18), (-4.85, -1.38, 1.14),
         (-6.70, -0.05, 0.96), (-6.00, -0.05, 0.96), 42)

    # Frase 2 (4.78-10.67s = f115-256): "Em 1612, Kojirô esperava na praia com noventa centímetros de aço."
    shot(108, 174, 'P03 Bainha cai na água rasa',
         (-1.25, -2.15, 1.08), (-1.00, -1.85, 0.64),
         (0.35, 0.05, 0.72), (0.12, 0.05, 0.20), 40)

    shot(174, 258, 'P04 Lâmina de noventa centímetros',
         (-1.15, -2.25, 0.96), (-1.55, -2.65, 1.28),
         (0.42, 0.00, 1.18), (0.38, 0.00, 1.26), 36)

    # Frase 3 (11.13-15.91s = f267-382): "Musashi veio de barco, lascando o remo antes de saltar na maré."
    shot(258, 300, 'P05 Barco encosta com Musashi na proa',
         (-1.35, -3.55, 1.48), (-1.65, -2.95, 1.30),
         (-3.25, -0.05, 1.02), (-2.90, -0.05, 1.00), 35)

    shot(300, 342, 'P06 Musashi salta na maré rasa',
         (-0.65, -2.55, 0.92), (-0.85, -2.20, 0.78),
         (-2.55, 0.00, 0.72), (-2.15, 0.00, 0.62), 38)

    # P07: Confronto épico frente a frente — Musashi (x=-2.10) e Kojirō (x=+0.80) ambos inteiros em quadro
    shot(342, 384, 'P07 Frente a frente: remo x nodachi',
         (-1.05, -4.75, 1.16), (-0.65, -4.25, 1.24),
         (-0.65, 0.00, 1.06), (-0.65, 0.00, 1.12), 34)
