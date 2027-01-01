"""PROJECT-07: main and terminal journeys. Candidate of Assignments 77 to 79."""

from project07_journeys.core import (
    Episode, JourneyStatus, Phase, Scale, StoryGraph, check_curve, check_spans,
    check_terminal, episode, journey, phases,
)

INTERFACE_VERSION = "0.3.0"

__all__ = (
    "Episode", "INTERFACE_VERSION", "JourneyStatus", "Phase", "Scale", "StoryGraph",
    "check_curve", "check_spans", "check_terminal", "episode", "journey", "phases",
)
