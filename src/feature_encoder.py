"""
Feature Encoder: Audio → Quantum States

Converts audio samples to quantum state representations for quantum fitness evaluation.
"""

import numpy as np
from typing import Tuple, Dict, List


class AudioFeatureEncoder:
    """Encode audio features as quantum states."""
    
    @staticmethod
    def amplitude_encode(samples: np.ndarray, normalize: bool = True) -> Dict:
        """
        Amplitude encoding: map normalized audio samples to qubit amplitudes.
        
        Each qubit amplitude encodes one audio sample:
        |ψ⟩ = (1/√N) ∑_i a_i |i⟩
        
        where a_i is the normalized sample value.
        
        Args:
            samples: Audio samples (shape: (n_samples,))
            normalize: Whether to normalize to [-1, 1]
            
        Returns:
            Dict with 'amplitudes' and metadata
        """
        samples = np.array(samples, dtype=np.float32)
        
        if normalize:
            max_val = np.max(np.abs(samples))
            if max_val > 0:
                samples = samples / max_val
        
        # Ensure |ψ⟩ is normalized (sum of squares = 1)
        norm = np.sqrt(np.sum(samples ** 2))
        if norm > 0:
            samples = samples / norm
        
        return {
            'type': 'amplitude_encoding',
            'amplitudes': samples,
            'n_qubits_required': int(np.ceil(np.log2(len(samples)))),
            'description': 'Each qubit amplitude encodes one sample'
        }
    
    @staticmethod
    def fourier_encode(samples: np.ndarray) -> Dict:
        """
        Fourier encoding: map spectral content to quantum phases.
        
        FFT → magnitude and phase information.
        Quantum state: ∑_k mag[k] e^(i*φ[k]) |k⟩
        
        Args:
            samples: Audio samples
            
        Returns:
            Dict with 'magnitudes', 'phases', and metadata
        """
        # Compute FFT
        fft_vals = np.fft.fft(samples)
        magnitudes = np.abs(fft_vals)
        phases = np.angle(fft_vals)
        
        # Normalize magnitudes
        max_mag = np.max(magnitudes)
        if max_mag > 0:
            magnitudes = magnitudes / max_mag
        
        # Ensure sum of squares = 1
        norm = np.sqrt(np.sum(magnitudes ** 2))
        if norm > 0:
            magnitudes = magnitudes / norm
        
        return {
            'type': 'fourier_encoding',
            'magnitudes': magnitudes,
            'phases': phases,
            'frequencies': np.fft.fftfreq(len(samples)),
            'n_qubits_required': int(np.ceil(np.log2(len(magnitudes)))),
            'description': 'Magnitude + phase encode spectral content'
        }
    
    @staticmethod
    def harmonic_encode(samples: np.ndarray, fundamental_freq: float = 440.0, sr: float = 44100.0) -> Dict:
        """
        Harmonic encoding: extract harmonic structure (pitch + overtones).
        
        Map harmonic ratios to quantum state for evaluating pitch purity.
        
        Args:
            samples: Audio samples
            fundamental_freq: Expected fundamental frequency (Hz)
            sr: Sample rate (Hz)
            
        Returns:
            Dict with harmonic content encoded
        """
        fft_vals = np.fft.fft(samples)
        magnitudes = np.abs(fft_vals)
        freqs = np.fft.fftfreq(len(samples), 1/sr)
        
        # Find peaks (harmonics)
        threshold = np.max(magnitudes) * 0.1
        peaks = np.where(magnitudes > threshold)[0]
        
        harmonic_mags = magnitudes[peaks]
        harmonic_freqs = freqs[peaks]
        
        # Normalize
        if len(harmonic_mags) > 0:
            harmonic_mags = harmonic_mags / np.max(harmonic_mags)
            norm = np.sqrt(np.sum(harmonic_mags ** 2))
            if norm > 0:
                harmonic_mags = harmonic_mags / norm
        
        return {
            'type': 'harmonic_encoding',
            'harmonic_magnitudes': harmonic_mags,
            'harmonic_frequencies': harmonic_freqs,
            'n_harmonics': len(peaks),
            'n_qubits_required': int(np.ceil(np.log2(max(len(peaks) + 1, 2)))),
            'description': 'Encode pitch and overtone structure'
        }
    
    @staticmethod
    def multi_feature_encode(samples: np.ndarray) -> Dict:
        """
        Combined encoding: amplitude + spectral + harmonic features.
        
        Concatenate multiple encodings for rich feature representation.
        
        Args:
            samples: Audio samples
            
        Returns:
            Dict with all encodings combined
        """
        amp_enc = AudioFeatureEncoder.amplitude_encode(samples)
        four_enc = AudioFeatureEncoder.fourier_encode(samples)
        harm_enc = AudioFeatureEncoder.harmonic_encode(samples)
        
        total_qubits = (
            amp_enc['n_qubits_required'] + 
            four_enc['n_qubits_required'] + 
            harm_enc['n_qubits_required']
        )
        
        return {
            'type': 'multi_feature_encoding',
            'amplitude': amp_enc,
            'fourier': four_enc,
            'harmonic': harm_enc,
            'n_qubits_required': total_qubits,
            'description': 'Combined amplitude + spectral + harmonic features'
        }


# Example usage
if __name__ == '__main__':
    # Simulate audio: simple sine wave
    sr = 44100
    duration = 0.1  # 100ms
    freq = 440  # A4
    
    t = np.linspace(0, duration, int(sr * duration))
    audio = np.sin(2 * np.pi * freq * t)
    
    encoder = AudioFeatureEncoder()
    
    # Test each encoding
    print("=== Amplitude Encoding ===")
    amp = encoder.amplitude_encode(audio)
    print(f"Qubits required: {amp['n_qubits_required']}")
    print(f"Amplitude shape: {amp['amplitudes'].shape}")
    
    print("\n=== Fourier Encoding ===")
    four = encoder.fourier_encode(audio)
    print(f"Qubits required: {four['n_qubits_required']}")
    print(f"Magnitude shape: {four['magnitudes'].shape}")
    
    print("\n=== Harmonic Encoding ===")
    harm = encoder.harmonic_encode(audio)
    print(f"Qubits required: {harm['n_qubits_required']}")
    print(f"Harmonics found: {harm['n_harmonics']}")
    
    print("\n=== Combined Encoding ===")
    multi = encoder.multi_feature_encode(audio)
    print(f"Total qubits required: {multi['n_qubits_required']}")
