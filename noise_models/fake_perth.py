from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime.fake_provider import FakePerth

def run(qc:QuantumCircuit, shots:int) -> dict:
    backend = FakePerth()
    noise_sim = AerSimulator.from_backend(backend=backend)
    pm = generate_preset_pass_manager(
        optimization_level=0,
        backend=backend,
        seed_transpiler=42
    )
    transpiled_qc = pm.run(qc)
    return noise_sim.run(transpiled_qc, shots=shots).result().get_counts()

def noisy_sim():
    backend = FakePerth()
    noisy_sim = AerSimulator.from_backend(backend=backend)
    return noisy_sim
