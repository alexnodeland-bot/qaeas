# Contributing to QAEAS

We welcome contributions! This document outlines how to contribute to the QAEAS project.

## Areas We Need Help With

### 1. Real Quantum Hardware Testing
- Run benchmarks on IBM Qiskit devices
- Test on IonQ or Amazon Braket
- Characterize noise and errors
- Validate speedup claims

### 2. Perceptual Audio Metrics
- Implement timbre distance metrics
- Add loudness/dynamic range measures
- Human listening tests
- Psychoacoustic fitness functions

### 3. Integration
- Full fugue-evo bridge (Rust FFI)
- quiver synthesis integration
- End-to-end pipeline testing

### 4. Optimization
- Error mitigation techniques
- Circuit compression
- Batch evaluation strategies
- Hybrid scheduling

### 5. Documentation
- Expand examples
- Add tutorials
- Create API documentation
- Write blog posts

## Getting Started

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/qaeas.git
   cd qaeas
   ```

2. **Create a development environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -e ".[dev]"
   ```

3. **Make your changes**
   - Write code following the style guide below
   - Add tests for new features
   - Update documentation

4. **Run tests**
   ```bash
   pytest tests/
   pytest --cov=qaeas tests/  # With coverage
   ```

5. **Submit a pull request**
   - Write a clear description of your changes
   - Reference any related issues
   - Ensure all tests pass

## Code Style

We follow PEP 8 with these additions:

- Line length: 88 characters (Black default)
- Type hints encouraged
- Docstrings for all public functions
- Comments for complex algorithms

### Format your code

```bash
# Auto-format with Black
black src/ examples/ tests/

# Check style
flake8 src/ examples/ tests/

# Type checking
mypy src/
```

## Testing

Write tests for new features:

```python
import pytest
from qaeas import QuantumFitnessEvaluator

def test_swap_test_circuit():
    evaluator = QuantumFitnessEvaluator()
    circuit = evaluator.swap_test_circuit(n_qubits=8)
    
    assert circuit.n_qubits > 0
    assert circuit.circuit_depth > 0
```

Run tests:

```bash
pytest tests/test_quantum_fitness_circuit.py -v
```

## Commit Messages

Follow [conventional commits](https://www.conventionalcommits.org/):

```
feat: add phase estimation circuit
fix: correct qubit count calculation
docs: update integration guide
test: add sweep test coverage
```

## Pull Request Process

1. Update the README.md if needed
2. Add entry to CHANGELOG.md
3. Ensure all tests pass
4. Get review from at least one maintainer
5. Squash commits if requested
6. Merge after approval

## Reporting Issues

Use GitHub issues with:

- Clear title and description
- Steps to reproduce (for bugs)
- Expected vs actual behavior
- Python version, OS, and dependencies

### Bug Report Template

```
**Describe the bug**
Clear and concise description of what happened.

**To Reproduce**
1. Install version X
2. Run code Y
3. Observe error

**Expected behavior**
What should have happened

**Environment**
- OS: macOS 13
- Python: 3.10
- qaeas: 0.1.0
```

## Roadmap

See [README.md](README.md) for the project roadmap and phase status.

## Questions?

- Open an issue for questions
- Check existing issues first
- Read the [documentation](docs/)
- Review code examples in [examples/](examples/)

## Code of Conduct

Be respectful and inclusive. We're all learning!

---

**Thank you for contributing to QAEAS!** 🎵⚛️
