"""Verifica a cobertura municipal e o rodízio paraibano."""
import json
from collections import Counter
from pathlib import Path

from src.previsao import config, estado


def _aneis(geometria):
    if geometria["type"] == "Polygon":
        return geometria["coordinates"]
    return [a for poligono in geometria["coordinates"] for a in poligono]


def main():
    dados = estado.carregar()
    locais = config.load_places()
    cidades = {p["id"]: p for p in locais["locations"] if p["type"] == "city"}
    regioes = Counter(i for r in dados["regioes"] for i in r["ids"])
    territorios = Counter(i for r in dados["territorios"] for i in r["ids"])
    assert regioes == territorios == Counter(cidades.keys())
    assert all(total == 1 for total in regioes.values())
    assert len(cidades) == len({p["ibge"] for p in cidades.values()}) == 223
    assert all(str(p["ibge"]).startswith("25") for p in cidades.values())
    assert len(dados["territorios"]) == 13
    oficial = json.loads(Path("config/regioes.json").read_text(encoding="utf-8"))
    assert {str(m["codigo_ibge"]) for r in oficial["regioes"] for m in r["municipios"]} == {
        str(p["ibge"]) for p in cidades.values()
    }
    malha = json.loads(Path("assets/pb/municipios.geojson").read_text())
    assert {str(p["ibge"]) for p in cidades.values()} == {
        str(f["properties"]["id"]) for f in malha["features"]
    }
    # Sede longe do próprio município = previsão de outro lugar.
    for f in malha["features"]:
        pontos = [q for a in _aneis(f["geometry"]) for q in a]
        p = next(c for c in cidades.values() if str(c["ibge"]) == str(f["properties"]["id"]))
        folga = 0.02
        assert min(q[0] for q in pontos) - folga <= p["longitude"] <= max(q[0] for q in pontos) + folga, p["name"]
        assert min(q[1] for q in pontos) - folga <= p["latitude"] <= max(q[1] for q in pontos) + folga, p["name"]
    # Todo município aparece no quadro de algum turno.
    por_turno = set(dados["quadro_por_turno"]["manha"]) | set(dados["quadro_por_turno"]["noite"])
    assert por_turno == {r["rotulo"] for r in dados["regioes"]}
    print(f"223 municípios, 23 microrregiões do IBGE, {len(dados['regioes'])} regiões no quadro.")


if __name__ == "__main__":
    main()
