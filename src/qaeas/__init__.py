"""
QAEAS: Quantum-Assisted Evolutionary Audio Synthesis

Bridge quantum computing, machine learning, and creative audio.
Use quantum circuits to accelerate genetic algorithm fitness evaluation.
"""

__version__ = "0.1.0"
__author__ = "Alex Nodeland"
__license__ = "MIT"

from .feature_encoder import AudioFeatureEncoder
from .quantum_fitness_circuit import QuantumFitnessEvaluator, QuantumCircuitSpec
from .hybrid_ga import HybridGeneticAlgorithm, AudioPatch, PatchSynthesizer

__all__ = [
    "AudioFeatureEncoder",
    "QuantumFitnessEvaluator",
    "QuantumCircuitSpec",
    "HybridGeneticAlgorithm",
    "AudioPatch",
    "PatchSynthesizer",
]
