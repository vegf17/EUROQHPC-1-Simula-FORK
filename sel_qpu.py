from pathlib import Path
import json
from qiskit_ibm_runtime import Batch, QiskitRuntimeService
from qiskit_ibm_runtime import EstimatorV2 as Estimator
from qiskit_ibm_runtime import SamplerV2 as Sampler

from qiskit_ibm_runtime.fake_provider import FakeAlgiers



def login_qpu(qpu:str):
    #this function needs to return the backend that we are going to use
    with open("credentials.json", "r") as f:
        credentials = json.load(f)
    if qpu=="IBM":
        # token = credentials["IBM"]["token"]
        # instance = credentials["IBM"]["instance"]
        # QiskitRuntimeService.save_account(
        #     token=token,
        #     instance=instance,
        #     overwrite=True,
        #     set_as_default=True
        # )
        # service = QiskitRuntimeService()
        # backends = service.backends()
        # for b in backends[:5]:
        #     print(f"  {b.name} ({b.num_qubits} qubits)")        
        # print(f"Account OK. {len(backends)} backend(s) available:")
        # backend=service.least_busy(operational=True, simulator=False)
        # print(f"IBM backend is {backend}")
        print("Authenticate with IBM")

        # creates a folder to store the results produce by the selected IBM QPU
        # if not Path(f"./data/results/IBM/{backend.name}").exists():
        #     Path(f"./data/results/IBM/{backend.name}").mkdir(parents=True)
            # output_folder = Path(f"./data/results/IBM/{backend.name}")
        
        return FakeAlgiers()
        # return backend
    
    elif qpu=="VLQ":
        pass
        # if config.environment == 'VLQ':
        #     config.output_type = 'Prob'
        #     # Authentication
        #     lexis_session = LexisSession()
        #     token = lexis_session.get_access_token()
        # else:
        #     token = None
    else:
        print(f"No credentials for {qpu}")