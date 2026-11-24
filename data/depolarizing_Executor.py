from tools.qops.QOPS.abstract_classes import Executor
from qiskit import generate_preset_pass_manager
from qiskit_ibm_runtime.estimator import EstimatorV2 as Estimator
from qiskit_ibm_runtime import Session, EstimatorOptions
from qiskit.quantum_info import SparsePauliOp
import numpy as np
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel
from noise_models.depolarizing import depolarizing
class depolarizing_Executor(Executor):
	def __init__(self):
		self.backend=AerSimulator(noise_model=NoiseModel().from_dict({'errors': [{'type': 'qerror', 'id': '105abf3a54614220a3344ddce5e75241', 'operations': ['h'], 'instructions': [[{'name': 'id', 'qubits': [0]}], [{'name': 'x', 'qubits': [0]}], [{'name': 'y', 'qubits': [0]}], [{'name': 'z', 'qubits': [0]}]], 'probabilities': [np.float64(0.9625), np.float64(0.0125), np.float64(0.0125), np.float64(0.0125)]}, {'type': 'qerror', 'id': '105abf3a54614220a3344ddce5e75241', 'operations': ['x'], 'instructions': [[{'name': 'id', 'qubits': [0]}], [{'name': 'x', 'qubits': [0]}], [{'name': 'y', 'qubits': [0]}], [{'name': 'z', 'qubits': [0]}]], 'probabilities': [np.float64(0.9625), np.float64(0.0125), np.float64(0.0125), np.float64(0.0125)]}, {'type': 'qerror', 'id': '105abf3a54614220a3344ddce5e75241', 'operations': ['z'], 'instructions': [[{'name': 'id', 'qubits': [0]}], [{'name': 'x', 'qubits': [0]}], [{'name': 'y', 'qubits': [0]}], [{'name': 'z', 'qubits': [0]}]], 'probabilities': [np.float64(0.9625), np.float64(0.0125), np.float64(0.0125), np.float64(0.0125)]}, {'type': 'qerror', 'id': '105abf3a54614220a3344ddce5e75241', 'operations': ['p'], 'instructions': [[{'name': 'id', 'qubits': [0]}], [{'name': 'x', 'qubits': [0]}], [{'name': 'y', 'qubits': [0]}], [{'name': 'z', 'qubits': [0]}]], 'probabilities': [np.float64(0.9625), np.float64(0.0125), np.float64(0.0125), np.float64(0.0125)]}, {'type': 'qerror', 'id': '105abf3a54614220a3344ddce5e75241', 'operations': ['u'], 'instructions': [[{'name': 'id', 'qubits': [0]}], [{'name': 'x', 'qubits': [0]}], [{'name': 'y', 'qubits': [0]}], [{'name': 'z', 'qubits': [0]}]], 'probabilities': [np.float64(0.9625), np.float64(0.0125), np.float64(0.0125), np.float64(0.0125)]}, {'type': 'qerror', 'id': '1cae083c91334b2782c4afdb88dc43b9', 'operations': ['cx'], 'instructions': [[{'name': 'pauli', 'qubits': [0, 1], 'params': ['II']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['IX']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['IY']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['IZ']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['XI']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['XX']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['XY']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['XZ']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['YI']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['YX']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['YY']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['YZ']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['ZI']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['ZX']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['ZY']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['ZZ']}]], 'probabilities': [np.float64(0.953125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125)]}, {'type': 'qerror', 'id': '1cae083c91334b2782c4afdb88dc43b9', 'operations': ['cz'], 'instructions': [[{'name': 'pauli', 'qubits': [0, 1], 'params': ['II']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['IX']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['IY']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['IZ']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['XI']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['XX']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['XY']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['XZ']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['YI']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['YX']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['YY']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['YZ']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['ZI']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['ZX']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['ZY']}], [{'name': 'pauli', 'qubits': [0, 1], 'params': ['ZZ']}]], 'probabilities': [np.float64(0.953125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125), np.float64(0.003125)]}]}))
		self.pass_manager=generate_preset_pass_manager(backend=self.backend, optimization_level=3)
		self.shots=1000

	def execute_test_cases(self, CUT, test_cases):
		pubs=[]
		for test_case in test_cases:
			cut=CUT.copy()
			isa_qc=self.pass_manager.run(cut)
			sp = [(k,v) for k,v in test_case.items()]
			M1 = SparsePauliOp.from_list(sp)
			isa_obs = M1.apply_layout(isa_qc.layout)
			pubs.append((isa_qc, isa_obs))

		with Session(backend=self.backend) as session:
			estimator=Estimator(mode=session, options=EstimatorOptions(default_shots=self.shots))
			results=estimator.run(pubs).result()

		return [x.data.evs for x in results]