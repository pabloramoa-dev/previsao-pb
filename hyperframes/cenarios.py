# -*- coding: utf-8 -*-
"""
cenarios.py — o chão do telão, um desenho por cenário.

`compor.paisagem` desenha o céu (gradiente, sol, nuvens, chuva) e chama
`desenhar(nome, ...)` para o resto: morros, cartão-postal, água, prédios e o
primeiro plano. O nome vem de `cenario` em config/estado.yaml.

Regras para um cenário novo:
  - recebe as mesmas cores do céu do dia (`morro`, `mar`) para mudar com o tempo;
  - determinístico: toda variação sai do `rng` recebido (semente fixa);
  - a faixa de y entre 1310 e 1920 é o primeiro plano, atrás da bancada;
  - classes `{uid}-mar` e `{uid}-bonde` são animadas pelo compositor se existirem.

`litoral` e `interior` são genéricos e servem a qualquer estado até o desenho
próprio dele ficar pronto.
"""


def _predios(rng, pt, base=1290, cores=("#e9e2d3", "#d9d3c4", "#f2ede2", "#cfd6d8"),
             alt=(90, 230)):
    predios = []
    x = -10
    while x < 1090:
        w, h = rng.randint(60, 110), rng.randint(*alt)
        cor = rng.choice(list(cores))
        jan = "".join(f'<rect x="{x + 12 + j * 22}" y="{base - h + 16 + k * 30}" width="12" height="16" fill="#8fa9b8"/>'
                      for k in range(max(1, h // 30 - 1)) for j in range(max(1, (w - 16) // 22)))
        predios.append(f'<rect x="{x}" y="{base - h}" width="{w}" height="{h + 30}" fill="{cor}" stroke="{pt}" stroke-width="4"/>{jan}')
        x += w + rng.randint(-4, 6)
    return "".join(predios)


_ONDAS_MAR = ("M-60 1205 q30 -12 60 0" + " t60 0" * 19)


def rio(*, morro, mar, uid, rng, pt, red):
    """Corcovado, Pão de Açúcar com o bondinho, orla, mar e o calçadão de ondas."""
    predios = _predios(rng, pt)
    onda = "M0 1395 " + " ".join(f"Q{45 + 90 * k} {1375 if k % 2 == 0 else 1415} {90 + 90 * k} 1395" for k in range(13))
    return f'''<path d="M-20 1180 L60 1080 C110 1010 150 930 200 900 L226 892 C260 920 300 1010 360 1080 L470 1180 Z" fill="{morro}" stroke="{pt}" stroke-width="5"/>
 <g transform="translate(213,846)" fill="{pt}"><rect x="-6" y="0" width="12" height="48"/><rect x="-30" y="10" width="60" height="9"/></g>
 <path d="M640 1180 C660 1110 700 1080 760 1075 C800 1078 820 1110 832 1150 L850 1180 Z" fill="{morro}" stroke="{pt}" stroke-width="5"/>
 <path d="M840 1180 C850 1050 880 930 950 905 C1010 900 1040 990 1060 1180 Z" fill="{morro}" stroke="{pt}" stroke-width="5"/>
 <path d="M770 1078 L948 908" stroke="{pt}" stroke-width="3"/>
 <g class="{uid}-bonde"><rect x="842" y="985" width="30" height="20" rx="4" fill="{red}" stroke="{pt}" stroke-width="3"/></g>
 <rect x="0" y="1170" width="1080" height="140" fill="{mar}"/>
 <path class="{uid}-mar" d="{_ONDAS_MAR}" fill="none" stroke="#e8f6fb" stroke-width="5" opacity="0.8"/>
 {predios}
 <rect x="0" y="1310" width="1080" height="610" fill="#f7f3ea"/>
 <path d="{onda}" fill="none" stroke="{pt}" stroke-width="22"/>
 <path d="{onda.replace("1395", "1475").replace("1375", "1455").replace("1415", "1495")}" fill="none" stroke="{pt}" stroke-width="22"/>'''


def litoral(*, morro, mar, uid, rng, pt, red):
    """Genérico de capital litorânea: colinas ao fundo, mar, orla e areia."""
    predios = _predios(rng, pt)
    return f'''<path d="M-20 1180 C120 1040 260 1010 420 1090 C520 1130 600 1160 700 1180 Z" fill="{morro}" stroke="{pt}" stroke-width="5"/>
 <path d="M620 1180 C760 1060 900 1040 1100 1120 L1100 1180 Z" fill="{morro}" stroke="{pt}" stroke-width="5"/>
 <rect x="0" y="1170" width="1080" height="140" fill="{mar}"/>
 <path class="{uid}-mar" d="{_ONDAS_MAR}" fill="none" stroke="#e8f6fb" stroke-width="5" opacity="0.8"/>
 {predios}
 <rect x="0" y="1310" width="1080" height="610" fill="#f3e6c4"/>
 <path d="M0 1330 q90 -22 180 0 t180 0 t180 0 t180 0 t180 0 t180 0" fill="none" stroke="{pt}" stroke-width="6" opacity="0.35"/>'''


def interior(*, morro, mar, uid, rng, pt, red):
    """Genérico de capital do interior: serra ao fundo, cidade e praça."""
    predios = _predios(rng, pt, alt=(110, 260))
    arvores = "".join(
        f'<g transform="translate({x},1300)"><rect x="-7" y="-46" width="14" height="50" fill="#6b4a32" stroke="{pt}" stroke-width="4"/>'
        f'<circle cx="0" cy="-72" r="38" fill="{morro}" stroke="{pt}" stroke-width="5"/></g>'
        for x in (70, 300, 560, 800, 1010))
    return f'''<path d="M-20 1200 L120 1030 L260 1120 L420 960 L600 1110 L760 1000 L940 1130 L1100 1040 L1100 1200 Z" fill="{morro}" stroke="{pt}" stroke-width="5"/>
 {predios}
 <rect x="0" y="1310" width="1080" height="610" fill="#dfe8c9"/>
 {arvores}
 <path d="M0 1400 H1080" stroke="{pt}" stroke-width="6" opacity="0.25"/>'''


def parana(*, morro, mar, uid, rng, pt, red):
    """Estufa do Jardim Botânico de Curitiba entre araucárias."""
    def araucaria(x, esc=1.0):
        copa = "".join(
            f'<path d="M{-w} {y} Q0 {y - 34} {w} {y} Q0 {y - 10} {-w} {y} Z" fill="{morro}" stroke="{pt}" stroke-width="5"/>'
            for w, y in ((70, -250), (52, -212), (36, -178)))
        return (f'<g transform="translate({x},1300) scale({esc})">'
                f'<rect x="-9" y="-250" width="18" height="254" fill="#6b4a32" stroke="{pt}" stroke-width="4"/>{copa}</g>')
    arcos = "".join(
        f'<path d="M{cx - r} 1290 A{r} {r * 1.15:.0f} 0 0 1 {cx + r} 1290 Z" fill="#dff1f4" stroke="{pt}" stroke-width="6"/>'
        f'<path d="M{cx} {1290 - r * 1.15:.0f} V1290 M{cx - r * .5:.0f} {1290 - r:.0f} V1290 M{cx + r * .5:.0f} {1290 - r:.0f} V1290" stroke="{pt}" stroke-width="3" fill="none"/>'
        for cx, r in ((400, 86), (680, 86), (540, 150)))
    canteiros = "".join(
        f'<ellipse cx="{x}" cy="{y}" rx="120" ry="26" fill="{cor}" stroke="{pt}" stroke-width="5"/>'
        for x, y, cor in ((250, 1400, "#e86a5c"), (540, 1440, "#ffd34e"), (830, 1400, "#e86a5c")))
    return f'''<path d="M-20 1220 C160 1080 320 1060 520 1130 C700 1190 860 1080 1100 1140 L1100 1220 Z" fill="{morro}" stroke="{pt}" stroke-width="5"/>
 {araucaria(110, 1.05)}{araucaria(960, 1.0)}{araucaria(840, .72)}
 {arcos}
 <rect x="0" y="1290" width="1080" height="630" fill="#cfe3b4"/>
 <path d="M512 1300 H568 L660 1920 H420 Z" fill="#f2ede2" stroke="{pt}" stroke-width="5"/>
 {canteiros}'''


def rio_grande_do_sul(*, morro, mar, uid, rng, pt, red):
    """Guaíba, Gasômetro, pampas e araucárias (ilustração estilizada)."""
    arvores = ''.join(
        f'<g transform="translate({x},1250)"><rect x="-8" y="-160" width="16" height="170" fill="#74513b" stroke="{pt}" stroke-width="4"/>'
        f'<path d="M-65 -145 Q0 -210 65 -145 Q0 -120 -65 -145 Z" fill="{morro}" stroke="{pt}" stroke-width="5"/></g>'
        for x in (140,930))
    gasometro=(f'<rect x="475" y="1045" width="145" height="225" fill="#d7c7ae" stroke="{pt}" stroke-width="6"/>'
               f'<rect x="550" y="890" width="24" height="155" fill="#b58d77" stroke="{pt}" stroke-width="6"/>')
    return (f'<path d="M-20 1260 Q300 1080 560 1220 T1100 1170 L1100 1300 L-20 1300 Z" fill="{morro}"/>'
            + _predios(rng, pt, base=1270, alt=(70,150)) + arvores + gasometro
            + f'<rect x="0" y="1270" width="1080" height="140" fill="{mar}"/>'
            + f'<path class="{uid}-mar" d="M-60 1335 q30 -12 60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0 t60 0" stroke="#ddf0f5" fill="none" stroke-width="5"/>'
            + f'<rect x="0" y="1410" width="1080" height="510" fill="#e8d9b7"/>')

def para(*, morro, mar, uid, rng, pt, red):
    """Belém: Ver-o-Peso com as torres, baía do Guajará, ilha de mata, açaizeiros
    e barcos regionais. Sem morros: a cidade é plana."""
    azul, azul_esc, telha = "#7fb2cf", "#4f86a8", "#5d7f95"
    # ilha de mata baixa no horizonte, do outro lado da baía
    copas = "".join(f"Q{x + 22} {1150 - rng.randint(4, 26)} {x + 45} 1158 " for x in range(-20, 1100, 45))
    ilha = f'<path d="M-20 1200 L-20 1158 {copas}L1110 1200 Z" fill="{morro}" stroke="{pt}" stroke-width="5"/>'

    def acai(x, alt, esc=1.0):
        folhas = "".join(
            f'<path d="M0 {-alt} Q{dx * .55:.0f} {-alt - sobe} {dx} {-alt + cai} Q{dx * .5:.0f} {-alt - sobe * .35:.0f} 0 {-alt} Z" '
            f'fill="{morro}" stroke="{pt}" stroke-width="4" stroke-linejoin="round"/>'
            for dx, sobe, cai in ((-92, 46, 46), (92, 46, 46), (-74, 74, -8), (74, 74, -8), (-34, 92, -62), (34, 92, -62)))
        return (f'<g transform="translate({x},1330) scale({esc})">'
                f'<path d="M-6 0 Q-2 {-alt / 2:.0f} -4 {-alt} H5 Q8 {-alt / 2:.0f} 8 0 Z" fill="#a08a6c" stroke="{pt}" stroke-width="4"/>'
                f'{folhas}<circle cx="-11" cy="{-alt + 20}" r="9" fill="#4b2a55" stroke="{pt}" stroke-width="3"/>'
                f'<circle cx="11" cy="{-alt + 24}" r="9" fill="#4b2a55" stroke="{pt}" stroke-width="3"/></g>')

    def barco(x, y, casco, faixa, esc=1.0):
        return (f'<g transform="translate({x},{y}) scale({esc})">'
                f'<rect x="-62" y="-58" width="112" height="44" fill="#f7f3ea" stroke="{pt}" stroke-width="5"/>'
                + "".join(f'<rect x="{k}" y="-46" width="18" height="18" fill="{azul_esc}" stroke="{pt}" stroke-width="3"/>' for k in (-50, -20, 10))
                + f'<rect x="-74" y="-70" width="136" height="14" rx="5" fill="{faixa}" stroke="{pt}" stroke-width="5"/>'
                f'<path d="M-98 -16 H92 L112 -34 L84 26 H-78 Z" fill="{casco}" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/>'
                f'<path d="M-90 0 H96" stroke="#f7f3ea" stroke-width="6"/></g>')

    def torre(cx, topo, larg, base=1330):
        m = larg / 2
        ponta = topo - larg * 1.25
        escamas = "".join(f'<path d="M{cx - m * f:.0f} {topo - larg * 1.25 * (1 - f):.0f} H{cx + m * f:.0f}" stroke="{pt}" stroke-width="3" opacity="0.45"/>'
                          for f in (.35, .6, .82))
        return (f'<rect x="{cx - m:.0f}" y="{topo}" width="{larg}" height="{base - topo}" fill="{azul}" stroke="{pt}" stroke-width="5"/>'
                f'<path d="M{cx - 13} {base} V{topo + 74} a13 15 0 0 1 26 0 V{base} Z" fill="{azul_esc}" stroke="{pt}" stroke-width="4"/>'
                f'<circle cx="{cx}" cy="{topo + 32}" r="11" fill="#f7f3ea" stroke="{pt}" stroke-width="4"/>'
                f'<path d="M{cx - m - 9:.0f} {topo} L{cx} {ponta:.0f} L{cx + m + 9:.0f} {topo} Z" fill="{telha}" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/>{escamas}'
                f'<path d="M{cx} {ponta:.0f} V{ponta - 26:.0f}" stroke="{pt}" stroke-width="5" stroke-linecap="round"/>')

    arcos = "".join(f'<path d="M{x} 1330 V1262 a19 21 0 0 1 38 0 V1330 Z" fill="{azul_esc}" stroke="{pt}" stroke-width="4"/>'
                    for x in range(588, 880, 58))
    mercado = (f'<path d="M552 1206 L612 1142 H868 L928 1206 Z" fill="{telha}" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/>'
               f'<path d="M640 1142 L668 1108 H812 L840 1142 Z" fill="{azul}" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/>'
               f'<rect x="560" y="1206" width="360" height="124" fill="{azul}" stroke="{pt}" stroke-width="5"/>'
               f'<path d="M560 1226 H920" stroke="#f7f3ea" stroke-width="7"/>{arcos}'
               f'{torre(546, 1150, 72)}{torre(934, 1150, 72)}')
    # barracas da feira na beira do cais
    toldos = "".join(
        f'<g transform="translate({x},1420)"><path d="M-46 0 V72 M46 0 V72" stroke="{pt}" stroke-width="6"/>'
        f'<path d="M-62 4 L-42 -36 H42 L62 4 Z" fill="{cor}" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="-52" y="42" width="104" height="32" fill="#a9794f" stroke="{pt}" stroke-width="5"/>'
        + "".join(f'<circle cx="{k}" cy="36" r="11" fill="{f}" stroke="{pt}" stroke-width="3"/>' for k, f in ((-34, "#4b2a55"), (-12, "#e8a93a"), (10, "#4b2a55"), (32, "#5f9a4c")))
        + '</g>' for x, cor in ((640, "#f7f3ea"), (800, "#ffd34e"), (960, "#f7f3ea")))
    pedras = "".join(f'<path d="M{x} {y} h{w}" stroke="{pt}" stroke-width="5" opacity="0.18" stroke-linecap="round"/>'
                     for x, y, w in ((60, 1370, 120), (420, 1362, 90), (250, 1440, 140), (520, 1470, 80), (90, 1500, 100), (700, 1512, 160)))
    return f'''{ilha}
 <rect x="0" y="1190" width="1080" height="140" fill="{mar}"/>
 <path class="{uid}-mar" d="{_ONDAS_MAR.replace("1205", "1222")}" fill="none" stroke="#e8f6fb" stroke-width="5" opacity="0.7"/>
 {barco(70, 1262, red, "#f7f3ea", .72)}{barco(440, 1282, "#2f8f83", "#ffd34e", .8)}
 {acai(1032, 330)}{acai(1072, 250, .9)}{acai(30, 300)}
 {mercado}
 <rect x="0" y="1330" width="1080" height="590" fill="#e3d6bd"/>
 <path d="M0 1332 H1080" stroke="{pt}" stroke-width="8"/>
 {pedras}{toldos}'''


def maranhao(*, morro, mar, uid, rng, pt, red):
    """Casarões de azulejo de São Luís, dunas e lagoas dos Lençóis, buritis e
    uma biana de vela colorida. Sem morros: o litoral é baixo."""
    areia, sombra, telha, azul = "#f3ead6", "#dccfb2", "#c4714a", "#4f86b8"

    def duna(d, cor):
        return f'<path d="{d}" fill="{cor}" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/>'

    dunas = (duna("M430 1260 Q560 1120 690 1150 Q800 1175 900 1100 Q1000 1060 1110 1120 V1260 Z", areia)
             + f'<path d="M900 1100 Q880 1180 960 1255 H1110 V1120 Q1000 1060 900 1100 Z" fill="{sombra}" opacity="0.75"/>'
             + f'<path d="M690 1150 Q640 1200 680 1255 H800 Q730 1200 690 1150 Z" fill="{sombra}" opacity="0.75"/>')

    def azulejos(x, y, larg, alt):
        """Losangos azuis em grade: lembra a fachada, sem copiar nenhuma."""
        passo = 26
        return "".join(
            f'<path d="M{x + i * passo + 13} {y + j * passo + 4} l9 9 -9 9 -9 -9 Z" fill="{azul}" opacity="0.55"/>'
            for i in range(larg // passo) for j in range(alt // passo))

    def janela(x, y, porta=False):
        h = 78 if porta else 58
        return (f'<path d="M{x - 17} {y + h} V{y + 14} a17 15 0 0 1 34 0 V{y + h} Z" fill="#2f6b57" stroke="{pt}" stroke-width="4"/>'
                f'<path d="M{x} {y + 2} V{y + h}" stroke="{pt}" stroke-width="3"/>'
                + ("" if porta else f'<path d="M{x - 24} {y + h} h48 M{x - 22} {y + h - 18} h44 M{x - 14} {y + h} v-18 M{x} {y + h} v-18 M{x + 14} {y + h} v-18" stroke="{pt}" stroke-width="3" fill="none"/>'))

    def casarao(x, larg, topo, cor, ladrilho, vaos):
        base, passo = 1330, larg / vaos
        meio = (topo + base) // 2 + 6
        centros = [int(x + passo * (k + .5)) for k in range(vaos)]
        return (f'<rect x="{x}" y="{topo}" width="{larg}" height="{base - topo}" fill="{cor}" stroke="{pt}" stroke-width="5"/>'
                + (azulejos(x + 4, topo + 8, larg - 8, base - topo - 12) if ladrilho else "")
                + "".join(janela(c, topo + 26) + janela(c, base - 78, True) for c in centros)
                + f'<rect x="{x}" y="{meio}" width="{larg}" height="9" fill="#ffffff" stroke="{pt}" stroke-width="3"/>'
                f'<path d="M{x - 12} {topo} L{x + 18} {topo - 42} H{x + larg - 18} L{x + larg + 12} {topo} Z" fill="{telha}" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/>'
                + "".join(f'<path d="M{k} {topo - 38} V{topo - 4}" stroke="{pt}" stroke-width="3" opacity="0.35"/>' for k in range(x + 26, x + larg - 14, 20)))

    casas = (casarao(-30, 180, 1096, "#f4f8fb", True, 3) + casarao(150, 150, 1130, "#f0c75e", False, 3)
             + casarao(300, 180, 1082, "#e9f1f7", True, 3))

    def buriti(x, alt, esc=1.0):
        """Palmeira de folha em leque, comum nas veredas e na beira dos rios."""
        leques = "".join(
            f'<g transform="translate(0,{-alt}) rotate({a})"><path d="M0 0 V-58" stroke="{pt}" stroke-width="5"/>'
            f'<path d="M0 -44 L-40 -78 L-24 -88 L-20 -108 L-7 -98 L0 -120 L7 -98 L20 -108 L24 -88 L40 -78 Z" fill="{morro}" stroke="{pt}" stroke-width="4" stroke-linejoin="round"/></g>'
            for a in (-118, 118, -78, 78, -38, 38, 0))
        return (f'<g transform="translate({x},1330) scale({esc})"><rect x="-8" y="{-alt}" width="16" height="{alt}" fill="#a58a68" stroke="{pt}" stroke-width="4"/>{leques}</g>')

    biana = (f'<g transform="translate(700,1296)"><path d="M0 -8 V-150" stroke="{pt}" stroke-width="7" stroke-linecap="round"/>'
             f'<path d="M6 -146 Q92 -96 84 -26 L6 -20 Z" fill="#ffb52e" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/>'
             f'<path d="M6 -84 Q60 -72 87 -56" stroke="{red}" stroke-width="12" fill="none"/>'
             f'<path d="M-76 -10 H94 L74 24 H-54 Z" fill="{red}" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/>'
             f'<path d="M-68 2 H86" stroke="#f7f3ea" stroke-width="6"/></g>')
    ondinhas = "".join(f'<path d="M{x} {y} q{w // 2} -14 {w} 0" stroke="{sombra}" stroke-width="7" fill="none" stroke-linecap="round"/>'
                       for x, y, w in ((60, 1400, 150), (430, 1382, 120), (760, 1500, 170), (120, 1560, 190), (520, 1610, 150), (900, 1660, 140)))
    lagoas = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{mar}" stroke="{pt}" stroke-width="5"/>'
                     f'<path d="M{x - rx * .5:.0f} {y - ry * .2:.0f} h{rx * .6:.0f}" stroke="#e8f6fb" stroke-width="5" stroke-linecap="round" opacity="0.8"/>'
                     for x, y, rx, ry in ((250, 1470, 170, 30), (860, 1425, 190, 34)))
    return f'''{dunas}
 <rect x="0" y="1250" width="1080" height="80" fill="{mar}"/>
 <path class="{uid}-mar" d="{_ONDAS_MAR.replace("1205", "1274")}" fill="none" stroke="#e8f6fb" stroke-width="5" opacity="0.7"/>
 {biana}{buriti(910, 250)}{buriti(1040, 330)}
 {casas}
 <rect x="0" y="1330" width="1080" height="590" fill="{areia}"/>
 <path d="M0 1332 H1080" stroke="{pt}" stroke-width="8"/>
 {ondinhas}{lagoas}'''


def paraiba(*, morro, mar, uid, rng, pt, red):
    """Do litoral ao Cariri: falésia com farol e coqueiros à direita, jangada no
    mar e, na frente, lajedo de pedras redondas com mandacarus."""
    barro, barro2, areia, sombra, pedra, pedra2, cacto = (
        "#d9794f", "#b85c39", "#f3e3c0", "#dcc79c", "#c9b79f", "#a89581", "#3f8f5a")

    falesia = (f'<path d="M560 1262 Q600 1236 640 1228 L676 1120 Q720 1092 790 1096 Q900 1080 1110 1088 V1262 Z" fill="{barro}" stroke="{pt}" stroke-width="6" stroke-linejoin="round"/>'
               f'<path d="M660 1168 Q760 1150 860 1164 T1110 1152 M646 1212 Q780 1194 900 1208 T1110 1200" fill="none" stroke="{barro2}" stroke-width="9" stroke-linecap="round"/>'
               f'<path d="M668 1124 Q720 1084 790 1090 Q900 1072 1110 1080 V1104 Q900 1100 800 1114 Q730 1112 668 1124 Z" fill="{morro}" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/>')
    farol = (f'<g transform="translate(790,1096)"><path d="M-30 0 L-19 -168 H19 L30 0 Z" fill="#fbf8f0" stroke="{pt}" stroke-width="6" stroke-linejoin="round"/>'
             f'<path d="M-26 -58 H26 L23 -100 H-23 Z" fill="{red}" stroke="{pt}" stroke-width="4"/>'
             f'<rect x="-27" y="-180" width="54" height="13" fill="{pt}"/><rect x="-17" y="-214" width="34" height="34" fill="#ffe08a" stroke="{pt}" stroke-width="5"/>'
             f'<path d="M-25 -214 L0 -240 L25 -214 Z" fill="{red}" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/></g>')

    def coqueiro(x, base, alt, curva):
        topo = f"{x + curva} {base - alt}"
        folhas = "".join(
            f'<path d="M0 0 Q{dx * .5:.0f} {dy - 34} {dx} {dy} Q{dx * .5:.0f} {dy - 8} 0 0 Z" fill="{morro}" stroke="{pt}" stroke-width="4" stroke-linejoin="round"/>'
            for dx, dy in ((-88, 26), (88, 26), (-70, -18), (70, -18), (-34, 56), (36, 56)))
        return (f'<path d="M{x} {base} Q{x + curva * .2:.0f} {base - alt * .6:.0f} {topo}" fill="none" stroke="{pt}" stroke-width="22" stroke-linecap="round"/>'
                f'<path d="M{x} {base} Q{x + curva * .2:.0f} {base - alt * .6:.0f} {topo}" fill="none" stroke="#a5835c" stroke-width="13" stroke-linecap="round"/>'
                f'<g transform="translate({topo.replace(" ", ",")})">{folhas}<circle cx="-9" cy="10" r="9" fill="#8a5a34" stroke="{pt}" stroke-width="3"/><circle cx="10" cy="11" r="9" fill="#8a5a34" stroke="{pt}" stroke-width="3"/></g>')

    jangada = (f'<g transform="translate(470,1300)"><path d="M-8 -6 L10 -168" stroke="{pt}" stroke-width="7" stroke-linecap="round"/>'
               f'<path d="M12 -166 Q100 -104 92 -22 L-2 -18 Z" fill="#fffdf5" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/>'
               f'<path d="M8 -112 Q58 -90 82 -76" stroke="#ffb52e" stroke-width="12" fill="none"/>'
               f'<path d="M-84 -10 H100 L88 14 H-72 Z" fill="#c98b4b" stroke="{pt}" stroke-width="5" stroke-linejoin="round"/></g>')

    def mandacaru(x, base, esc):
        braco = lambda d: (f'<path d="{d}" fill="none" stroke="{pt}" stroke-width="42" stroke-linecap="round" stroke-linejoin="round"/>'
                           f'<path d="{d}" fill="none" stroke="{cacto}" stroke-width="31" stroke-linecap="round" stroke-linejoin="round"/>'
                           f'<path d="{d}" fill="none" stroke="#2f7046" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
        return (f'<g transform="translate({x},{base}) scale({esc})">' + braco("M0 -96 H-52 V-176") + braco("M0 -132 H50 V-222") + braco("M0 0 V-262")
                + f'<circle cx="0" cy="-284" r="13" fill="#fff6f0" stroke="{pt}" stroke-width="4"/><circle cx="-52" cy="-198" r="10" fill="{red}" stroke="{pt}" stroke-width="4"/></g>')

    def pedrao(cx, cy, rx, ry):
        """Bloco arredondado de granito, como nos lajedos do Cariri."""
        return (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{pedra}" stroke="{pt}" stroke-width="6"/>'
                f'<path d="M{cx - rx * .55:.0f} {cy + ry * .62:.0f} Q{cx} {cy + ry * .95:.0f} {cx + rx * .7:.0f} {cy + ry * .45:.0f}" fill="none" stroke="{pedra2}" stroke-width="11" stroke-linecap="round"/>'
                f'<path d="M{cx - rx * .5:.0f} {cy - ry * .4:.0f} Q{cx - rx * .2:.0f} {cy - ry * .72:.0f} {cx + rx * .15:.0f} {cy - ry * .66:.0f}" fill="none" stroke="#e6d9c5" stroke-width="8" stroke-linecap="round"/>')

    lajedo = (mandacaru(300, 1322, .82) + pedrao(66, 1218, 104, 88) + pedrao(196, 1272, 76, 58)
              + f'<path d="M-20 1340 V1296 Q90 1268 220 1300 Q320 1316 372 1340 Z" fill="{pedra}" stroke="{pt}" stroke-width="6" stroke-linejoin="round"/>'
              + f'<path d="M20 1322 Q120 1300 230 1322" fill="none" stroke="{pedra2}" stroke-width="8" stroke-linecap="round"/>')
    ondinhas = "".join(f'<path d="M{x} {y} q{w // 2} -14 {w} 0" stroke="{sombra}" stroke-width="7" fill="none" stroke-linecap="round"/>'
                       for x, y, w in ((60, 1400, 150), (430, 1382, 120), (760, 1430, 170), (120, 1560, 190), (520, 1610, 150), (900, 1660, 140)))
    return f'''{falesia}{farol}{coqueiro(910, 1092, 150, 26)}{coqueiro(1016, 1092, 190, -22)}
 <rect x="0" y="1250" width="1080" height="80" fill="{mar}"/>
 <path class="{uid}-mar" d="{_ONDAS_MAR.replace("1205", "1274")}" fill="none" stroke="#e8f6fb" stroke-width="5" opacity="0.7"/>
 {jangada}
 <rect x="0" y="1330" width="1080" height="590" fill="{areia}"/>
 <path d="M0 1332 H1080" stroke="{pt}" stroke-width="8"/>
 {lajedo}{ondinhas}'''


CENARIOS = {'rio': rio, 'litoral': litoral, 'interior': interior, 'parana': parana, 'rio_grande_do_sul': rio_grande_do_sul,
            'para': para, 'maranhao': maranhao, 'paraiba': paraiba}


def desenhar(nome, **cores):
    if nome not in CENARIOS:
        raise KeyError(f'cenario desconhecido: {nome!r} (existem: {", ".join(sorted(CENARIOS))})')
    return CENARIOS[nome](**cores)
