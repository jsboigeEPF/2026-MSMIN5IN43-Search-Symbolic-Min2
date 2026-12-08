"""Read-only analysis of real ConstrainAI archives; never generates text."""

from .archives import ArchiveError, FINAL_RUNS, EXPERIMENTS, load_experiment, load_final, load_history
from .metrics import aggregate

__all__ = ['ArchiveError', 'FINAL_RUNS', 'EXPERIMENTS', 'load_experiment', 'load_final', 'load_history', 'aggregate']
