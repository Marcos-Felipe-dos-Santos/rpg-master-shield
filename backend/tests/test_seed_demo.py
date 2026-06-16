"""Tests for seed_demo reset behavior.

Verifica que seed() e idempotente:
- Segunda execucao nao levanta excecao.
- Dados nao ficam duplicados.
- Pin resultante tem map_id preenchido e coords 0-1.

O fixture `isolated_data` (autouse em conftest.py) ja redireciona
config.CAMPAIGNS_DIR para um diretorio temporario, portanto os dados
reais do usuario nunca sao tocados.
"""
import pytest

from app.scripts.seed_demo import seed, DEMO_SLUG
from app.services import campaign_service, map_pin_service, faction_service, session_service, threat_clock_service


def test_seed_first_run():
    """Primeira execucao do seed: cria a campanha sem erros."""
    seed()

    campaigns = campaign_service.list_campaigns()
    slugs = [c.slug for c in campaigns]
    assert DEMO_SLUG in slugs, f"Campanha demo nao encontrada apos seed. Slugs: {slugs}"


def test_seed_reset_idempotent():
    """Segunda execucao: remove e recria sem erros e sem duplicar dados.

    As entidades sem guard idempotente (factions, sessions, threat_clocks)
    acumulariam a cada execucao se o reset nao ocorresse — por isso sao as
    melhores sentinelas para provar que o reset realmente limpou o banco.
    """
    # Primeira execucao — cria tudo.
    seed()

    # Simula banco pre-existente com schema que pode estar desatualizado:
    # basta rodar seed de novo com a campanha ja no disco.
    seed()  # deve limpar e recriar sem excecao

    # Entidades sem guard idempotente: sem reset, acumulariam.
    assert len(faction_service.list_factions(DEMO_SLUG)) == 1, "Faccoes duplicaram — reset nao ocorreu"
    assert len(session_service.list_sessions(DEMO_SLUG)) == 1, "Sessoes duplicaram — reset nao ocorreu"
    assert len(threat_clock_service.list_clocks(DEMO_SLUG)) == 1, "ThreatClocks duplicaram — reset nao ocorreu"

    # Nao deve haver duplicata de campanha demo.
    campaigns = campaign_service.list_campaigns()
    demo_campaigns = [c for c in campaigns if c.slug == DEMO_SLUG]
    assert len(demo_campaigns) == 1, (
        f"Esperava 1 campanha demo, encontrou {len(demo_campaigns)}"
    )


def test_seed_pin_has_map_id_and_normalized_coords():
    """Pin criado pelo seed deve ter map_id preenchido e coords entre 0 e 1."""
    seed()

    pins = map_pin_service.list_pins(DEMO_SLUG)
    assert pins, "Nenhum pin criado pelo seed"

    # Verifica apenas o primeiro pin (Clayhost)
    pin = pins[0]
    assert pin.map_id is not None, "pin.map_id nao deve ser None"
    assert 0.0 <= pin.x <= 1.0, f"pin.x fora do intervalo 0-1: {pin.x}"
    assert 0.0 <= pin.y <= 1.0, f"pin.y fora do intervalo 0-1: {pin.y}"


def test_seed_reset_clears_preexisting_data():
    """Reset deve apagar dados da execucao anterior antes de recriar.

    Exercita o caminho critico: banco existe em disco, seed() deve detectar,
    remover (via delete_campaign que limpa engine cache) e recriar schema
    atual. Se nao fizer isso, falha com 'no such column' ou dados duplicados.
    """
    # Primeira execucao — cria dados.
    seed()
    pins_first = map_pin_service.list_pins(DEMO_SLUG)
    assert len(pins_first) == 1

    # Segunda execucao — reset + recriacao.
    seed()
    pins_second = map_pin_service.list_pins(DEMO_SLUG)

    # Deve haver exatamente 1 pin (nao acumula).
    assert len(pins_second) == 1, (
        f"Esperava 1 pin apos reset, encontrou {len(pins_second)}"
    )
    # Pin deve manter map_id e coords validos.
    pin = pins_second[0]
    assert pin.map_id is not None
    assert 0.0 <= pin.x <= 1.0
    assert 0.0 <= pin.y <= 1.0
