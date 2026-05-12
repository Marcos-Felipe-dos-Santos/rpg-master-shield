"""Dice rolling service — persists rolls to SQLite."""
import json
from datetime import datetime, timezone
from sqlmodel import Session, select
from app.core.database import get_engine
from app.dice.roller import roll as roll_dice
from app.models.dice import DiceRoll, DiceRollResponse


def _session(slug: str):
    return Session(get_engine(slug))


def roll_and_save(campaign: str, expression: str, mode: str = "normal") -> DiceRollResponse:
    result = roll_dice(expression, mode)
    with _session(campaign) as s:
        dr = DiceRoll(
            expression=expression,
            mode=mode,
            rolls=json.dumps(result["rolls"]),
            modifier=result["modifier"],
            total=result["total"],
            details=json.dumps(result["details"]) if result["details"] else "",
            created_at=datetime.now(timezone.utc),
        )
        s.add(dr)
        s.commit()
        s.refresh(dr)
        return DiceRollResponse(
            id=dr.id,
            expression=dr.expression,
            mode=dr.mode,
            rolls=result["rolls"],
            modifier=dr.modifier,
            total=dr.total,
            details=result["details"],
            created_at=dr.created_at.isoformat(),
        )


def get_history(campaign: str, limit: int = 20) -> list[DiceRollResponse]:
    with _session(campaign) as s:
        items = s.exec(select(DiceRoll).order_by(DiceRoll.id.desc()).limit(limit)).all()
        results = []
        for dr in items:
            results.append(DiceRollResponse(
                id=dr.id,
                expression=dr.expression,
                mode=dr.mode,
                rolls=json.loads(dr.rolls) if dr.rolls else [],
                modifier=dr.modifier,
                total=dr.total,
                details=json.loads(dr.details) if dr.details else None,
                created_at=dr.created_at.isoformat(),
            ))
        return results
