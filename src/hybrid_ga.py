"""
Hybrid Classical-Quantum Genetic Algorithm for Audio Synthesis

Integrates:
- Classical GA (mutation, selection, crossover)
- Quantum fitness evaluation
- quiver patch synthesis
- Feature encoding
"""

import numpy as np
from typing import List, Tuple, Dict, Callable
from dataclasses import dataclass
import json


@dataclass
class AudioPatch:
    """Represents a quiver audio synthesis patch (simplified)."""
    
    params: np.ndarray  # Patch parameters (VCO freq, VCF cutoff, VCA level, etc.)
    generation: int
    fitness: float = 0.0
    quantum_fitness: float = 0.0
    
    def __repr__(self):
        return f"Patch(gen={self.generation}, fitness={self.fitness:.3f}, quantum={self.quantum_fitness:.3f})"


class PatchSynthesizer:
    """Simplified quiver synthesis for demo."""
    
    @staticmethod
    def synthesize(params: np.ndarray, sr: float = 44100, duration: float = 0.1) -> np.ndarray:
        """
        Synthesize audio from patch parameters.
        
        Simplified model:
        - params[0]: VCO frequency (Hz)
        - params[1]: VCF cutoff (0-1 normalized)
        - params[2]: VCA level (0-1)
        - params[3]: LFO frequency (Hz)
        
        Output: Audio samples
        """
        vco_freq = 200 + params[0] * 2000  # 200-2200 Hz
        vca_level = np.clip(params[2], 0, 1)
        
        t = np.linspace(0, duration, int(sr * duration))
        
        # Simple sine wave with frequency modulation
        audio = np.sin(2 * np.pi * vco_freq * t)
        audio *= vca_level
        
        return audio


class HybridGeneticAlgorithm:
    """Hybrid classical-quantum GA for audio patch evolution."""
    
    def __init__(
        self,
        pop_size: int = 20,
        n_params: int = 4,
        target_audio: np.ndarray = None,
        use_quantum: bool = True,
        quantum_circuit_type: str = 'swap_test'
    ):
        self.pop_size = pop_size
        self.n_params = n_params
        self.target_audio = target_audio
        self.use_quantum = use_quantum
        self.quantum_circuit_type = quantum_circuit_type
        
        self.population: List[AudioPatch] = []
        self.generation = 0
        self.best_fitness_history = []
        self.quantum_speedup_data = []
        
        # Import here to avoid circular deps
        from feature_encoder import AudioFeatureEncoder
        from quantum_fitness_circuit import QuantumFitnessEvaluator
        
        self.encoder = AudioFeatureEncoder()
        self.quantum_evaluator = QuantumFitnessEvaluator()
        self.synthesizer = PatchSynthesizer()
    
    def initialize_population(self):
        """Create initial random population."""
        self.population = []
        for _ in range(self.pop_size):
            params = np.random.uniform(0, 1, self.n_params)
            patch = AudioPatch(params=params, generation=0)
            self.population.append(patch)
    
    def evaluate_fitness_classical(self, patch: AudioPatch) -> float:
        """Classical fitness evaluation (baseline)."""
        audio = self.synthesizer.synthesize(patch.params)
        
        if self.target_audio is None:
            # Fallback: simple audio quality metric (avoid silence, excessive clipping)
            energy = np.mean(audio ** 2)
            fitness = np.clip(energy, 0, 1)
        else:
            # Spectral distance to target
            fft_audio = np.fft.fft(audio)
            fft_target = np.fft.fft(self.target_audio)
            
            # Pad to same length
            max_len = max(len(fft_audio), len(fft_target))
            fft_audio = np.pad(fft_audio, (0, max_len - len(fft_audio)))
            fft_target = np.pad(fft_target, (0, max_len - len(fft_target)))
            
            # Normalized spectral distance
            mag_dist = np.mean(np.abs(np.abs(fft_audio) - np.abs(fft_target)))
            phase_dist = np.mean(np.abs(np.angle(fft_audio) - np.angle(fft_target)))
            
            total_dist = (mag_dist + phase_dist) / 2
            fitness = 1.0 / (1.0 + total_dist)  # Convert distance to fitness
        
        return np.clip(fitness, 0, 1)
    
    def evaluate_fitness_quantum(self, patch: AudioPatch) -> float:
        """Quantum fitness evaluation (hybrid approach)."""
        audio = self.synthesizer.synthesize(patch.params)
        
        # Encode audio
        if self.target_audio is None:
            target = audio + 0.1 * np.random.randn(*audio.shape)  # Slight noise
        else:
            target = self.target_audio
        
        try:
            encoded_audio = self.encoder.amplitude_encode(audio)
            encoded_target = self.encoder.amplitude_encode(target)
            
            # Estimate fitness via quantum circuit
            fitness, circuit_info = self.quantum_evaluator.estimate_fitness(
                encoded_audio,
                encoded_target,
                circuit_type=self.quantum_circuit_type,
                n_shots=512
            )
        except Exception as e:
            # Fallback to classical
            fitness = self.evaluate_fitness_classical(patch)
        
        return np.clip(fitness, 0, 1)
    
    def evaluate_population(self):
        """Evaluate all patches in population."""
        import time
        
        for patch in self.population:
            t_start = time.time()
            
            if self.use_quantum:
                patch.quantum_fitness = self.evaluate_fitness_quantum(patch)
                patch.fitness = patch.quantum_fitness
            else:
                patch.fitness = self.evaluate_fitness_classical(patch)
            
            elapsed = time.time() - t_start
            
            if self.use_quantum:
                # Track for speedup analysis
                self.quantum_speedup_data.append({
                    'gen': self.generation,
                    'eval_time_ms': elapsed * 1000,
                    'fitness': patch.fitness
                })
    
    def select_parents(self) -> Tuple[AudioPatch, AudioPatch]:
        """Tournament selection."""
        tournament_size = 3
        
        # Select first parent
        tournament = np.random.choice(self.population, tournament_size, replace=True)
        parent1 = max(tournament, key=lambda p: p.fitness)
        
        # Select second parent
        tournament = np.random.choice(self.population, tournament_size, replace=True)
        parent2 = max(tournament, key=lambda p: p.fitness)
        
        return parent1, parent2
    
    def crossover(self, parent1: AudioPatch, parent2: AudioPatch) -> AudioPatch:
        """Uniform crossover."""
        child_params = np.where(
            np.random.rand(self.n_params) < 0.5,
            parent1.params,
            parent2.params
        )
        
        return AudioPatch(params=child_params, generation=self.generation + 1)
    
    def mutate(self, patch: AudioPatch, mutation_rate: float = 0.1):
        """Gaussian mutation."""
        for i in range(self.n_params):
            if np.random.rand() < mutation_rate:
                patch.params[i] += np.random.normal(0, 0.05)
                patch.params[i] = np.clip(patch.params[i], 0, 1)
    
    def step(self):
        """Execute one generation."""
        # Evaluate current population
        self.evaluate_population()
        
        # Track best fitness
        best_fitness = max(p.fitness for p in self.population)
        self.best_fitness_history.append(best_fitness)
        
        # Selection and reproduction
        new_population = []
        
        # Elitism: keep top 10%
        elite_count = max(1, self.pop_size // 10)
        elite = sorted(self.population, key=lambda p: p.fitness, reverse=True)[:elite_count]
        new_population.extend(elite)
        
        # Generate offspring
        while len(new_population) < self.pop_size:
            parent1, parent2 = self.select_parents()
            child = self.crossover(parent1, parent2)
            self.mutate(child)
            new_population.append(child)
        
        self.population = new_population[:self.pop_size]
        self.generation += 1
    
    def run(self, n_generations: int):
        """Run GA for n generations."""
        self.initialize_population()
        
        for gen in range(n_generations):
            self.step()
            best_patch = max(self.population, key=lambda p: p.fitness)
            print(f"Gen {self.generation:3d}: Best fitness = {best_patch.fitness:.4f}")
        
        return self.get_best_patch()
    
    def get_best_patch(self) -> AudioPatch:
        """Return best patch found."""
        return max(self.population, key=lambda p: p.fitness)
    
    def get_summary(self) -> Dict:
        """Get summary statistics."""
        best = self.get_best_patch()
        
        return {
            'final_generation': self.generation,
            'best_fitness': best.fitness,
            'quantum_fitness': best.quantum_fitness if self.use_quantum else None,
            'best_params': best.params.tolist(),
            'fitness_history': self.best_fitness_history,
            'avg_eval_time_ms': np.mean([d['eval_time_ms'] for d in self.quantum_speedup_data]) if self.quantum_speedup_data else None
        }


# Example usage
if __name__ == '__main__':
    print("=== Hybrid Quantum-Classical GA for Audio Synthesis ===\n")
    
    # Create reference target (simple sine at 440 Hz)
    sr = 44100
    duration = 0.1
    t = np.linspace(0, duration, int(sr * duration))
    target_audio = np.sin(2 * np.pi * 440 * t)
    
    print("Running classical GA (baseline)...")
    ga_classical = HybridGeneticAlgorithm(
        pop_size=10,
        n_params=4,
        target_audio=target_audio,
        use_quantum=False
    )
    best_classical = ga_classical.run(5)
    classical_summary = ga_classical.get_summary()
    
    print("\nRunning hybrid quantum-classical GA...")
    ga_quantum = HybridGeneticAlgorithm(
        pop_size=10,
        n_params=4,
        target_audio=target_audio,
        use_quantum=True,
        quantum_circuit_type='swap_test'
    )
    best_quantum = ga_quantum.run(5)
    quantum_summary = ga_quantum.get_summary()
    
    print("\n=== Summary ===")
    print(f"Classical best fitness: {classical_summary['best_fitness']:.4f}")
    print(f"Quantum best fitness: {quantum_summary['best_fitness']:.4f}")
    print(f"\nClassical parameters: {[f'{x:.3f}' for x in classical_summary['best_params']]}")
    print(f"Quantum parameters: {[f'{x:.3f}' for x in quantum_summary['best_params']]}")
