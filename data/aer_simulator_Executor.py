from tools.qops.QOPS.abstract_classes import Executor
from qiskit import generate_preset_pass_manager
from qiskit_ibm_runtime.estimator import EstimatorV2 as Estimator
from qiskit_ibm_runtime import Session, EstimatorOptions
from qiskit.quantum_info import SparsePauliOp
from qiskit_aer import AerSimulator

class aer_simulator_Executor(Executor):
	def __init__(self):
		self.backend=AerSimulator()
		self.backend.set_option("method", "statevector")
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