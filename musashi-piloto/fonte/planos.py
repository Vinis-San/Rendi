def montar(shot):
    # Piloto 16.0 s (384 quadros a 24 fps) sincronizado a piloto_voz.timestamps.json
    # Frase 1 (0.00-4.32s = f0-104): "Como vencer a maior espada do Japão com um pedaço de remo?"
    shot(0, 54, 'P01 Kojirō desembainha a nodachi',
         (1.45, -2.55, 1.32), (1.10, -2.15, 1.44),
         (0.05, 0.12, 1.15), (0.00, 0.18, 1.28), 38)

    shot(54, 108, 'P02 Musashi lasca o remo no barco',
         (-7.15, -1.65, 1.22), (-6.35, -1.45, 1.16),
         (-8.10, -0.15, 0.88), (-7.20, -0.10, 0.88), 44)

    # Frase 2 (4.78-10.67s = f115-256): "Em 1612, Kojirô esperava na praia com noventa centímetros de aço."
    shot(108, 174, 'P03 Bainha cai na água rasa',
         (1.30, -2.10, 0.72), (0.85, -1.75, 0.56),
         (-0.18, 0.10, 0.28), (-0.25, 0.25, 0.12), 40)

    shot(174, 258, 'P04 Lâmina de noventa centímetros',
         (0.95, -2.25, 0.92), (1.35, -2.75, 1.38),
         (0.02, 0.08, 1.24), (0.00, 0.05, 1.36), 36)

    # Frase 3 (11.13-15.91s = f267-382): "Musashi veio de barco, lascando o remo antes de saltar na maré."
    shot(258, 300, 'P05 Barco encosta na praia rasa',
         (-3.60, -3.10, 1.65), (-2.95, -2.45, 1.35),
         (-4.85, -0.10, 0.95), (-4.40, -0.05, 0.85), 35)

    shot(300, 342, 'P06 Salto na maré rasa',
         (-2.15, -1.85, 0.68), (-1.75, -1.45, 0.52),
         (-3.35, 0.00, 0.24), (-3.25, 0.00, 0.22), 42)

    shot(342, 384, 'P07 Musashi apoia o remo frente a Kojirō',
         (-4.45, -2.35, 0.92), (-4.15, -2.05, 1.56),
         (-2.85, 0.05, 1.18), (-1.65, 0.10, 1.36), 34)
