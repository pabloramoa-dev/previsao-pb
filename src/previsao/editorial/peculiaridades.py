"""Peculiaridades regionais da Paraíba: uma frase por vídeo, amarrada ao dado do dia.

As frases e as condições ficam em config/peculiaridades.yaml. Esta parte só
decide qual delas o dia sustenta. Sem condição atendida, não entra frase.
A escolha é determinística (mesma previsão = mesma frase), porque o vídeo e a
legenda são montados em etapas separadas do workflow.
"""
from __future__ import annotations

import re
from datetime import date
from typing import Any

import yaml

from .. import estado
from .formats import batida


def carregar() -> list[dict[str, Any]]:
    caminho = estado.config_dir() / 'peculiaridades.yaml'
    if not caminho.exists():
        return []
    return list((yaml.safe_load(caminho.read_text(encoding='utf-8')) or {}).get('frases') or [])


def _n(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _hora_pico(loc) -> int | None:
    horas = [(r['precipitation'], int(str(r['time'])[11:13])) for r in loc.get('hourly') or []
             if _n(r.get('precipitation')) and r['precipitation'] >= 0.5 and len(str(r.get('time', ''))) >= 13]
    return max(horas)[1] if horas else None


def _cidade(regra: dict[str, Any], locs: list[dict[str, Any]]) -> dict[str, Any] | None:
    """A cidade que sustenta a frase; None se o dia não a sustenta."""
    if regra.get('regioes'):
        ids = {i for rotulo, pontos, _ in estado.regioes(todas=True)
               if rotulo in regra['regioes'] for i in pontos}
        locs = [l for l in locs if l.get('id') in ids]
    if not locs:
        return None
    if regra.get('seco'):
        chuva = [l.get('rain_mm') for l in locs]
        if not all(_n(v) for v in chuva) or max(chuva) >= 1:
            return None
    candidatas = []
    for l in locs:
        vento = max([v for v in (l.get('wind_max_kmh'), l.get('wind_gust_max_kmh')) if _n(v)], default=None)
        if 'chuva_mm' in regra and not (_n(l.get('rain_mm')) and l['rain_mm'] >= regra['chuva_mm']):
            continue
        if 'max_c' in regra and not (_n(l.get('max_c')) and l['max_c'] >= regra['max_c']):
            continue
        if 'min_ate' in regra and not (_n(l.get('min_c')) and l['min_c'] <= regra['min_ate']):
            continue
        if 'vento_kmh' in regra and not (vento is not None and vento >= regra['vento_kmh']):
            continue
        if 'pico' in regra:
            h = _hora_pico(l)
            if h is None or not regra['pico'][0] <= h <= regra['pico'][1]:
                continue
        # A cidade citada é a que mais justifica a frase: a mais fria na de
        # frio, a mais chuvosa na de chuva, a mais quente na de calor.
        frio = -l['min_c'] if 'min_ate' in regra else 0
        candidatas.append((frio, (l.get('rain_mm') or 0) if 'chuva_mm' in regra else 0, l.get('max_c') or 0, l.get('name', ''), l))
    return max(candidatas, key=lambda c: c[:4])[4] if candidatas else None


def escolher(bloco: dict[str, Any], turno_noite: bool = False) -> dict[str, Any] | None:
    """{'id', 'fala'} da peculiaridade do dia, alternando entre as que cabem."""
    try:
        dia = date.fromisoformat(str(bloco.get('date'))[:10])
    except ValueError:
        return None
    locs = bloco.get('locations') or []
    regionais, gerais = [], []
    for regra in carregar():
        if dia.month not in regra['meses']:
            continue
        cidade = _cidade(regra, locs)
        if cidade:
            texto = regra['fala'].replace('{cidade}', cidade['name'])
            (regionais if regra.get('regioes') else gerais).append({'id': regra['id'], 'fala': texto})
    # A frase do estado inteiro reveza com as regionais como se fosse mais uma.
    opcoes = regionais + gerais
    if not opcoes:
        return None
    # O segundo termo evita que, com número par de opções, a manhã e a noite
    # fiquem presas sempre às mesmas frases.
    k = dia.toordinal() * 2 + int(turno_noite)
    return opcoes[(k + k // len(opcoes)) % len(opcoes)]


def batida_regional(bloco: dict[str, Any], amanha: bool) -> dict[str, Any] | None:
    achada = escolher(bloco, amanha)
    if not achada:
        return None
    # Regra de voz da rede: o substantivo "seca" é dito com "ê" fechado.
    voz = re.sub(r'\bseca\b', 'sêca', achada['fala'])
    return batida(voz, 'nenhum', achada['fala'], regional=achada['id'])


# Formatos fora do boletim útil que também falam do dia de hoje.
FORMATOS_DE_HOJE = {'chove_onde'}


def _de_hoje(snapshot: dict[str, Any], formato: str | None) -> dict[str, Any] | None:
    if formato not in FORMATOS_DE_HOJE:
        return None
    return batida_regional((snapshot.get('forecast') or {}).get('today') or {}, False)


def incluir(batidas: list[dict[str, Any]], snapshot: dict[str, Any], formato: str) -> list[dict[str, Any]]:
    """Acrescenta a frase regional antes do quadro, nos formatos sem boletim útil."""
    if any((b.get('dados') or {}).get('regional') for b in batidas):
        return batidas
    nova = _de_hoje(snapshot, formato)
    if not nova:
        return batidas
    i = next((k for k, b in enumerate(batidas) if k and b.get('tipo') in ('resumo', 'cta')), len(batidas))
    return batidas[:i] + [nova] + batidas[i:]


def linha_legenda(snapshot: dict[str, Any], formato: str | None) -> str:
    achada = _de_hoje(snapshot, formato)
    return '🌎 ' + achada['legenda'] if achada else ''
