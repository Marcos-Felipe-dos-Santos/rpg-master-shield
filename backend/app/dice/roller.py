"""Safe dice roller — NO eval, regex-based parser only."""
import re
import random

DICE_RE = re.compile(r"^(\d*)d(\d+)([+-]\d+)?$", re.IGNORECASE)


def parse(notation: str) -> tuple[int, int, int]:
    """Parse 'NdX+M' → (count, sides, modifier). Raises ValueError on bad input."""
    notation = notation.strip().lower().replace(" ", "")
    m = DICE_RE.match(notation)
    if not m:
        raise ValueError(f"Invalid dice notation: {notation}")
    count = int(m.group(1)) if m.group(1) else 1
    sides = int(m.group(2))
    modifier = int(m.group(3)) if m.group(3) else 0
    if count < 1 or count > 100:
        raise ValueError("Dice count must be 1–100")
    if sides < 2 or sides > 100:
        raise ValueError("Dice sides must be 2–100")
    return count, sides, modifier


def roll(notation: str, mode: str = "normal") -> dict:
    """Roll dice. mode: 'normal', 'advantage', 'disadvantage'."""
    count, sides, modifier = parse(notation)

    if mode in ("advantage", "disadvantage"):
        r1 = [random.randint(1, sides) for _ in range(count)]
        r2 = [random.randint(1, sides) for _ in range(count)]
        if mode == "advantage":
            chosen = r1 if sum(r1) >= sum(r2) else r2
        else:
            chosen = r1 if sum(r1) <= sum(r2) else r2
        details = {"roll1": r1, "roll2": r2, "chosen": "roll1" if chosen is r1 else "roll2"}
        rolls = chosen
    else:
        rolls = [random.randint(1, sides) for _ in range(count)]
        details = None

    return {
        "expression": notation,
        "count": count,
        "sides": sides,
        "modifier": modifier,
        "rolls": rolls,
        "total": sum(rolls) + modifier,
        "mode": mode,
        "details": details,
    }
