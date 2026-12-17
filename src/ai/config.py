"""Search settings for the three computer-player levels."""

from enum import Enum
from ai.models import AIConfig, EvalWeights


class Mode(Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


WEIGHTS = EvalWeights(distance=12, walls=3, mobility=2)
CONFIGS = {
    Mode.EASY: AIConfig(depth=0, weights=WEIGHTS, use_astar=False),
    Mode.MEDIUM: AIConfig(depth=3, weights=WEIGHTS, use_astar=False),
    Mode.HARD: AIConfig(depth=32, weights=WEIGHTS, use_astar=False, time_limit=2.0),
}


def get_config(mode: Mode) -> AIConfig:
    return CONFIGS[mode]
