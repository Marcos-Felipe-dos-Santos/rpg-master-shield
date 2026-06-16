"""Seed a demo campaign with sample data for testing/demo purposes.

Usage:
    cd backend
    python -m app.scripts.seed_demo
"""
import sys
from pathlib import Path

# Ensure imports work
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from app.services import campaign_service, note_service, map_pin_service, session_service
from app.services import secret_service, scene_service, dice_service, table_service
from app.services import campaign_map_service
from app.models.map_pin import MapPinCreate
from app.models.campaign_map import CampaignMapCreate
from app.models.session import SessionCreate
from app.models.secret import SecretCreate
from app.models.scene import SceneCreate
from app.models.table import TableCreate
from app.markdown.parser import slugify

DEMO_NAME = "Marés de Cinzas"
DEMO_SLUG = slugify(DEMO_NAME)


def _reset_demo(slug: str) -> None:
    """Remove a campanha demo existente para garantir schema atual.

    Usa campaign_service.delete_campaign() em vez de shutil.rmtree direto
    para que o cache de engines SQLModel seja limpo antes da remoção.
    Isso evita que uma engine com schema antigo seja reaproveitada na
    recriação.
    """
    try:
        campaign_service.delete_campaign(slug)
        print(f"   Campanha demo anterior removida ({slug}), recriando do zero...")
    except FileNotFoundError:
        pass  # Primeira execução — sem campanha anterior, tudo certo.


def seed():
    print("🏴‍☠️ Criando campanha demo: Marés de Cinzas...")

    # Reset: remove campanha demo existente (schema pode estar desatualizado).
    _reset_demo(DEMO_SLUG)

    # 1. Campaign
    try:
        c = campaign_service.create_campaign("Marés de Cinzas", "Campanha pirata no Mar de Cinzas", "D&D 5e")
        slug = c.slug
        print(f"   ✓ Campanha criada: {slug}")
    except Exception as e:
        print(f"   ⚠ Campanha já existe ou erro: {e}")
        slug = "marés-de-cinzas"

    # 2. Notes (3)
    n1 = note_service.create_note(slug, "Clayhost",
        "Porto principal do Mar de Cinzas. Controlado pelo Conselho dos Capitães.\n\n"
        "Locais importantes:\n- [[Mercado Negro de Clayhost]]\n- Porto velho\n- Taverna do Kraken\n\n"
        "NPCs conhecidos:\n- [[Doran Velas-Negras]]\n- Mestra Yelena (curandeira)",
        category="locations", tags=["cidade", "porto"])
    print(f"   ✓ Nota: {n1.title}")

    n2 = note_service.create_note(slug, "Mercado Negro de Clayhost",
        "Rede de contrabando que opera nos becos de [[Clayhost]].\n\n"
        "O que se encontra:\n- Poções proibidas\n- Mapas de naufrágios\n- Informações sobre rotas mercantes\n\n"
        "Rumor: a loja de poções é fachada para algo maior.",
        category="locations", tags=["comércio", "underground"])
    print(f"   ✓ Nota: {n2.title}")

    n3 = note_service.create_note(slug, "Doran Velas-Negras",
        "Capitão pirata veterano de [[Clayhost]]. Conhecido por nunca perder uma aposta.\n\n"
        "- Navio: A Lâmina Salgada\n- Tripulação: ~30 marinheiros\n- Reputação: temido mas justo\n\n"
        "Segredo: sabe a localização de um tesouro antigo.",
        category="npcs", tags=["npc", "pirata", "capitão"])
    print(f"   ✓ Nota: {n3.title}")

    # 3. Default map + pin (normalized 0-1 coords) — idempotent
    existing_maps = campaign_map_service.list_maps(slug)
    if existing_maps:
        demo_map = existing_maps[0]
        print(f"   ⚠ Mapa já existe: {demo_map.name} (id={demo_map.id})")
    else:
        demo_map = campaign_map_service.create_map(slug, CampaignMapCreate(
            name="default",
            image_path="default",
            is_active=True,
        ))
        print(f"   ✓ Mapa: {demo_map.name} (id={demo_map.id}, active={demo_map.is_active})")

    existing_pins = map_pin_service.list_pins(slug)
    if existing_pins:
        pin = existing_pins[0]
        print(f"   ⚠ Pin já existe: {pin.name} ({pin.x}, {pin.y})")
    else:
        # Clayhost at center of map (normalized 0-1)
        pin = map_pin_service.create_pin(slug, MapPinCreate(
            name="Clayhost", x=0.5, y=0.5, pin_type="city", map_id=demo_map.id,
        ))
        print(f"   ✓ Pin: {pin.name} ({pin.x}, {pin.y}) map_id={pin.map_id}")

    # 4. Session
    sess = session_service.create_session(slug, SessionCreate(title="Sessão 03 - Rua de Comércio", number=3))
    print(f"   ✓ Sessão: #{sess.number} {sess.title}")

    # 5. Secret
    sec = secret_service.create_secret(slug, SecretCreate(
        title="Loja de poções é fachada",
        content="A loja de poções do Mercado Negro é controlada pelo culto do Leviatã. Eles usam a fachada para recrutar marinheiros.",
    ))
    print(f"   ✓ Segredo: {sec.title}")

    # 6. Scene
    sc = scene_service.create_scene(slug, SceneCreate(
        title="Contato do mercado negro",
        content="Os jogadores encontram um informante no beco atrás da taverna. Ele oferece um mapa em troca de proteção.",
        location="Clayhost - Beco do Kraken",
    ))
    print(f"   ✓ Cena: {sc.title}")

    # 7. Quick table
    qt = table_service.create_table(slug, TableCreate(
        name="Rumores da Taverna",
        entries=[
            {"min_val": 1, "max_val": 1, "text": "Um navio fantasma foi visto perto do Recife dos Ossos.", "weight": 1},
            {"min_val": 2, "max_val": 2, "text": "O Conselho dos Capitães vai se reunir em lua cheia.", "weight": 1},
            {"min_val": 3, "max_val": 3, "text": "Dizem que Doran encontrou um mapa para a Ilha do Leviatã.", "weight": 1},
            {"min_val": 4, "max_val": 4, "text": "A guarda portuária está subornada. Qualquer um pode entrar.", "weight": 1},
            {"min_val": 5, "max_val": 5, "text": "Um kraken foi avistado na Baía das Lâminas.", "weight": 1},
            {"min_val": 6, "max_val": 6, "text": "Nada de interessante hoje. O rum está bom, pelo menos.", "weight": 1},
        ],
    ))
    print(f"   ✓ Tabela: {qt['name']} ({len(qt['entries'])} entradas)")

    # 8. Dice roll
    dr = dice_service.roll_and_save(slug, "1d20+5")
    print(f"   ✓ Rolagem demo: 1d20+5 = {dr.total}")

    # 9. Phase 1.2 Entities
    from app.services import threat_clock_service, faction_service, event_log_service, quick_note_service
    from app.models.threat_clock import ThreatClockCreate
    from app.models.faction import FactionCreate
    from app.models.event_log import EventLogCreate
    from app.models.quick_note import QuickNoteCreate

    # Activate session
    session_service.activate_session(slug, sess.id)
    print(f"   ✓ Sessão ativada")

    # Threat Clock
    tc = threat_clock_service.create_clock(slug, ThreatClockCreate(title="Ataque do Leviatã", max_value=6))
    threat_clock_service.advance_clock(slug, tc.id)
    print(f"   ✓ Threat Clock: {tc.title} ({tc.current_value}/{tc.max_value})")

    # Faction
    from app.models.faction import FactionCreate, ReputationUpdate
    fac = faction_service.create_faction(slug, FactionCreate(name="Irmandade Escarlate"))
    faction_service.update_reputation(slug, fac.id, ReputationUpdate(value=2, notes="Ajudaram o capitão"))
    print(f"   ✓ Facção: {fac.name}")

    # Event Log & Quick Note
    event_log_service.create_event(slug, EventLogCreate(title="A taverna explodiu", event_type="manual", session_id=sess.id))
    quick_note_service.create_quick_note(slug, sess.id, QuickNoteCreate(content="Os jogadores descobriram o mapa.", type="note"))
    print(f"   ✓ Event Log & Quick Note criados")

    print("\n✅ Campanha demo criada com sucesso!")
    print(f"   Acesse: http://localhost:5173 → selecione '{c.name}'")


if __name__ == "__main__":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    seed()
