"""Regressões específicas do destino e filtros da Paraíba."""
import datetime as dt
from pathlib import Path
import pytest
import yaml
from plantao_pb import coletar, renderizar, simulacao


def test_cadastro_pb_e_filtro_inmet(monkeypatch):
    places = coletar.locais()
    assert len(places) == 223
    assert all(str(p['ibge']).startswith('25') for p in places)
    requested = []
    class Response:
        def json(self):
            return {'hoje':[{'id':1,'municipios':'Vitória - ES (3205309)'},
                            {'id':2,'municipios':'João Pessoa - PB (2507507)'}], 'futuro':[]}
        content=b'<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2"><status>Test</status></alert>'
    def get(url,params=None):
        requested.append(url)
        return Response()
    monkeypatch.setattr(coletar,'obter',get)
    coletar.avisos_inmet(dt.datetime.now(dt.timezone.utc))
    assert any(u.endswith('/2') for u in requested)
    assert not any(u.endswith('/1') for u in requested)


def test_legenda_alerta_pb_sem_hashtags(tmp_path,monkeypatch):
    monkeypatch.setattr(renderizar,'OUT',tmp_path)
    script=renderizar.roteiro(simulacao.consulta_simulada())
    assert '@previsaopb' in script['legenda']
    assert '#' not in script['legenda']
    assert script['simulacao'] is True


def test_identidade_e_historia_isoladas():
    config=yaml.safe_load(Path('config/estado.yaml').read_text())
    assert config['handle']=='previsaopb'
    assert config['uf']=='PB'
    assert not any(config['hashtags'].values())
    assert config['duracao_max_s']==120


@pytest.fixture
def canal(monkeypatch):
    """Configuração real da Paraíba (a bateria do motor usa a de referência)."""
    from src.previsao import estado
    monkeypatch.setenv('PREVISAO_CONFIG_DIR',str(Path('config').resolve()))
    estado.limpar_cache();yield estado;estado.limpar_cache()


def test_regioes_e_nomes_atuais():
    config=yaml.safe_load(Path('config/estado.yaml').read_text())
    onde={i:r['rotulo'] for r in config['regioes'] for i in r['ids']}
    assert len(onde)==223
    assert (onde['areia'],onde['cabaceiras'],onde['pombal'],onde['pitimbu'])==('Brejo','Cariri','Alto Sertão','Grande João Pessoa')
    # Nomes atuais do IBGE; o nome antigo de Tacima continua reconhecido.
    assert {'joca_claudino','sao_vicente_do_serido','tacima'}<=set(onde)
    p=next(p for p in yaml.safe_load(Path('config/locais.yaml').read_text())['locations'] if p['id']=='tacima')
    assert 'Campo de Santana' in p['aliases']


def test_rodizio_passa_por_todos_os_municipios(canal):
    from src.previsao import rodizio
    estado=canal;config=estado.carregar()
    regioes={r[0]:r for r in estado.regioes(todas=True)}
    reg={'municipios':{}}
    for n in range(60):
        d=dt.date(2027,1,1)+dt.timedelta(days=n)
        for turno in ('manha','noite'):
            quadro=[regioes[r] for r in estado.quadro_do_turno(turno,d)]
            for mid in rodizio.escolher(quadro,d,turno,reg).values():
                reg['municipios'][mid]={'ultima':d.isoformat()}
    assert len(reg['municipios'])==223


def _bloco(data,**cidades):
    return {'date':data,'locations':[dict(id=k,name=n,**v) for k,(n,v) in cidades.items()]}


def test_peculiaridade_so_entra_com_dado_que_sustenta(canal):
    from src.previsao.editorial.peculiaridades import escolher
    seco=_bloco('2027-02-10',patos=('Patos',dict(rain_mm=0,max_c=33)))
    assert escolher(seco) is None
    chuva=_bloco('2027-02-10',coremas=('Coremas',dict(rain_mm=30,max_c=32)))
    achadas={escolher(dict(chuva,date=f'2027-02-{d:02d}'))['id'] for d in range(1,28)}
    assert achadas=={'sertao_inverno','acudes_coremas','chuva_no_interior'}
    outubro=_bloco('2027-10-10',patos=('Patos',dict(rain_mm=0,max_c=38)))
    assert escolher(outubro)['id'] in {'sertao_calor','sertao_seca'}
    sem_dado=_bloco('2027-10-10',patos=('Patos',dict(rain_mm=None,max_c=36)))
    assert escolher(sem_dado) is None


def test_barco_exige_vento(canal):
    from src.previsao.editorial.peculiaridades import _cidade,carregar
    regra=next(r for r in carregar() if r['id']=='litoral_barco')
    def jp(v): return [dict(id='joao_pessoa',name='João Pessoa',rain_mm=0,wind_max_kmh=v)]
    assert _cidade(regra,jp(35)) and not _cidade(regra,jp(18))


def test_frio_do_brejo_exige_minima_e_cita_a_mais_fria(canal):
    from src.previsao.editorial.peculiaridades import _cidade,carregar
    regra=next(r for r in carregar() if r['id']=='brejo_frio')
    def b(areia,bananeiras): return [dict(id='areia',name='Areia',rain_mm=9,min_c=areia),dict(id='bananeiras',name='Bananeiras',rain_mm=0,min_c=bananeiras)]
    assert _cidade(regra,b(18,17))['name']=='Bananeiras'
    assert _cidade(regra,b(21,20)) is None and _cidade(regra,b(None,None)) is None


def test_frase_de_calor_cita_a_cidade_mais_quente(canal):
    from src.previsao.editorial.peculiaridades import _cidade,carregar
    regra=next(r for r in carregar() if r['id']=='sertao_calor')
    locs=[dict(id='ibiara',name='Ibiara',rain_mm=0.4,max_c=37),dict(id='patos',name='Patos',rain_mm=0,max_c=38)]
    assert _cidade(regra,locs)['name']=='Patos'


def test_regioes_das_frases_existem_no_quadro(canal):
    from src.previsao.editorial.peculiaridades import carregar
    rotulos={r[0] for r in canal.regioes(todas=True)}
    assert all(set(f['regioes'])<=rotulos for f in carregar())


def test_frase_regional_tambem_no_formato_contraste(canal):
    from src.previsao.editorial.peculiaridades import incluir,linha_legenda
    snap={'forecast':{'today':_bloco('2027-02-10',coremas=('Coremas',dict(rain_mm=30,max_c=32)))}}
    b=[dict(tipo='nenhum',fala='a'),dict(tipo='resumo',fala='b',dados={}),dict(tipo='cta',fala='c')]
    novo=incluir(b,snap,'chove_onde')
    assert [x['tipo'] for x in novo]==['nenhum','nenhum','resumo','cta']
    assert novo[1]['legenda'] in linha_legenda(snap,'chove_onde')
    assert incluir(novo,snap,'chove_onde')==novo      # não repete
    assert incluir(b,snap,'fim_de_semana')==b


def test_seca_tem_e_fechado_so_na_voz(canal):
    from src.previsao.editorial.peculiaridades import batida_regional
    b=[batida_regional(_bloco(f'2027-10-{d:02d}',patos=('Patos',dict(rain_mm=0,max_c=38))),False) for d in range(1,9)]
    alvo=[x for x in b if x['dados']['regional']=='sertao_seca']
    assert alvo and all('sêca' in x['fala'] and 'da seca' in x['legenda'] for x in alvo)


def test_quadro_alterna_as_regioes_de_um_dia_para_o_outro(canal):
    estado=canal;todas={r[0] for r in estado.regioes(todas=True)}
    assert len(todas)==13
    for n in range(10):
        d=dt.date(2026,12,30)+dt.timedelta(days=n);amanha=d+dt.timedelta(days=1)
        manha,noite=(set(estado.quadro_do_turno(t,d)) for t in ('manha','noite'))
        assert manha|noite==todas                                   # o dia tem todas
        assert manha|set(estado.quadro_do_turno('manha',amanha))==todas   # só a manhã, em 2 dias
        assert noite|set(estado.quadro_do_turno('noite',amanha))==todas   # só a noite, em 2 dias
        assert manha&set(estado.quadro_do_turno('manha',amanha))=={'Grande João Pessoa'}


def test_cenario_da_paraiba_em_todos_os_ceus(canal):
    import sys, xml.dom.minidom as xml
    sys.path.insert(0,'hyperframes')
    import compor
    assert canal.cenario()=='paraiba'
    for ceu in compor.CEUS:
        xml.parseString(compor.paisagem(ceu,'qd').strip())
