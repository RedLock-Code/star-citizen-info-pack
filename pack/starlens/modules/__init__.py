"""In-game info modules applied to a parsed global.ini."""

from starlens.modules.components import apply_components
from starlens.modules.consumables import apply_consumables
from starlens.modules.contracts import apply_contracts
from starlens.modules.fps import apply_fps
from starlens.modules.journal import apply_journal
from starlens.modules.mining import apply_mining
from starlens.modules.missiles import apply_missiles
from starlens.modules.weapons import apply_weapons

MODULE_ORDER = (
    ("contracts", apply_contracts),
    ("components", apply_components),
    ("weapons", apply_weapons),
    ("missiles", apply_missiles),
    ("fps", apply_fps),
    ("mining", apply_mining),
    ("consumables", apply_consumables),
    ("journal", apply_journal),
)
