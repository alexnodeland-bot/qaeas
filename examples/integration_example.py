#!/usr/bin/env python3
"""
Integration Example: QAEAS with fugue-evo + quiver

This example shows how to integrate QAEAS with your existing projects:
- fugue-evo: Probabilistic genetic algorithm (Rust)
- quiver: Audio synthesis library (Rust)
- QCSim: Quantum circuit simulator (Python backend)
"""

import sys
sys.path.insert(0, '../src')

from qaeas import (
    AudioFeatureEncoder,
    QuantumFitnessEvaluator,
    HybridGeneticAlgorithm,
    PatchSynthesizer,
)

# Example 1: Simple quantum fitness evaluation
print("=" * 70)
print("EXAMPLE 1: Quantum Fitness Evaluation")
print("=" * 70)

encoder = AudioFeatureEncoder()
evaluator = QuantumFitnessEvaluator()

# Create a patch (in production, this would come from quiver)
# Patch parameters: [VCO_freq, VCF_cutoff, VCA_level, LFO_freq]
patch_params = [0.5, 0.8, 0.7, 0.3]  # Normalized to [0, 1]

# Synthesize audio (in production, use quiver.Synth)
audio = PatchSynthesizer.synthesize(patch_params)

# Create target audio (reference)
target_audio = PatchSynthesizer.synthesize([0.48, 0.75, 0.7, 0.3])

# Encode both
encoded_patch = encoder.amplitude_encode(audio)
encoded_target = encoder.amplitude_encode(target_audio)

# Evaluate fitness using quantum circuit
fitness, circuit_info = evaluator.estimate_fitness(
    encoded_patch,
    encoded_target,
    circuit_type='swap_test',
    n_shots=512
)

print(f"\nPatch parameters: {[f'{x:.2f}' for x in patch_params]}")
print(f"Encoded to {encoded_patch['n_qubits_required']} qubits")
print(f"Fitness value: {fitness:.4f}")
print(f"Classical fidelity (reference): {circuit_info['classical_fidelity']:.4f}")
print(f"Measurement noise: ±{circuit_info['shot_noise']:.4f}")

# Example 2: Hybrid GA with classical baseline
print("\n" + "=" * 70)
print("EXAMPLE 2: Hybrid GA (Classical Baseline)")
print("=" * 70)

ga_classical = HybridGeneticAlgorithm(
    pop_size=10,
    n_params=4,
    target_audio=target_audio,
    use_quantum=False
)

print("\nRunning classical GA (5 generations)...")
best_classical = ga_classical.run(n_generations=5)
summary_classical = ga_classical.get_summary()

print(f"Final fitness: {summary_classical['best_fitness']:.4f}")
print(f"Best parameters: {[f'{x:.3f}' for x in summary_classical['best_params']]}")

# Example 3: Hybrid GA with quantum fitness
print("\n" + "=" * 70)
print("EXAMPLE 3: Hybrid GA (Quantum)")
print("=" * 70)

ga_quantum = HybridGeneticAlgorithm(
    pop_size=10,
    n_params=4,
    target_audio=target_audio,
    use_quantum=True,
    quantum_circuit_type='swap_test'
)

print("\nRunning quantum GA (5 generations)...")
best_quantum = ga_quantum.run(n_generations=5)
summary_quantum = ga_quantum.get_summary()

print(f"Final fitness: {summary_quantum['best_fitness']:.4f}")
print(f"Best parameters: {[f'{x:.3f}' for x in summary_quantum['best_params']]}")

# Comparison
print("\n" + "=" * 70)
print("COMPARISON")
print("=" * 70)

print(f"\nClassical GA:")
print(f"  - Final fitness: {summary_classical['best_fitness']:.4f}")
print(f"  - Avg eval time: {summary_classical['avg_eval_time_ms']:.2f}ms")

print(f"\nQuantum GA:")
print(f"  - Final fitness: {summary_quantum['best_fitness']:.4f}")
print(f"  - Avg eval time: {summary_quantum['avg_eval_time_ms']:.2f}ms")

improvement = (summary_quantum['best_fitness'] - summary_classical['best_fitness']) / summary_classical['best_fitness'] * 100
print(f"\nQuantum improvement: {improvement:+.1f}%")

# Example 4: Multi-feature encoding
print("\n" + "=" * 70)
print("EXAMPLE 4: Multi-Feature Encoding")
print("=" * 70)

multi_encoded = encoder.multi_feature_encode(audio)
print(f"\nCombined encoding requires {multi_encoded['n_qubits_required']} qubits")
print(f"  - Amplitude: {multi_encoded['amplitude']['n_qubits_required']} qubits")
print(f"  - Fourier:   {multi_encoded['fourier']['n_qubits_required']} qubits")
print(f"  - Harmonic:  {multi_encoded['harmonic']['n_qubits_required']} qubits")

# Example 5: Integration pseudocode
print("\n" + "=" * 70)
print("EXAMPLE 5: Integration with Your Projects")
print("=" * 70)

integration_code = """
# With fugue-evo (Rust):
# ─────────────────────
# In your fugue-evo GA, define a custom fitness function:

#   fn quantum_fitness(genome: &Trace) -> f64 {
#       let patch_params = extract_params(genome);
#       let audio = quiver::Synth::render(patch_params);
#       let encoded = encode_audio(audio);
#       quantum_evaluate(encoded)  // Calls Python via FFI
#   }

# Use it in your GA:
#   let result = ga.evolve(|g| quantum_fitness(g));

# With QCSim (Python):
# ────────────────────
# Use the quantum fitness evaluator as a backend:

#   from qaeas import QuantumFitnessEvaluator
#   from qcsim import QuantumCircuit
#   
#   evaluator = QuantumFitnessEvaluator()
#   circuit = QuantumCircuit(n_qubits=8)
#   fitness = evaluator.estimate_fitness(
#       encoded_patch,
#       encoded_target,
#       circuit_type='swap_test'
#   )

# With quiver (Rust):
# ───────────────────
# Synthesize patches and encode them:

#   use quiver::{Patch, Synth};
#   let patch = Patch::from_params(genome);
#   let audio = Synth::render(&patch, sr=44100, duration=0.1);
#   
#   // Send to Python for quantum evaluation
#   let fitness = python_evaluate(audio);
"""

print(integration_code)

print("\n" + "=" * 70)
print("Example complete! Check the documentation for more details.")
print("=" * 70)
