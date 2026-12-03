from pathlib import Path 
import json 
import importlib

from qiskit import QuantumCircuit

# from qiskit_aer import AerSimulator
# from qiskit_ibm_runtime.fake_provider import FakeAlgiers

from tools.qops.QOPS.Test_CUT_CPS import get_compact_program_specification_Z
from tools.qops.QOPS.Tester import Circuit_Tester

from main import NOISE_MODEL, FAKE_PROVIDERS

QOPS_PATH = "./tools/qops/"
CONFIG_QOPS = QOPS_PATH + "config_qops.json"


def qpu_imports_executor(backend, env) -> str:
    s=""
    if env=="IBM":
        s+="from qiskit_ibm_runtime import QiskitRuntimeService\n"
        s+="import json\n"
    return s

def qpu_for_executor(backend, env) -> str:
    print(backend.name)
    s=""
    if env=="IBM":
        s+=f"\t\tself.backend=QiskitRuntimeService().backend(name=\"{backend.name}\")\n"
        # s+="\t\twith open(\"credentials.json\", \"r\") as f:\n"
        # s+="\t\t\tcredentials = json.load(f)\n"
        # s+="\t\tservice = QiskitRuntimeService(\n"
        # s+="\t\t\t\tchannel=\"ibm_cloud\",\n"
        # s+="\t\t\t\ttoken=credentials[\"IBM\"][\"token\"],\n"
        # s+="\t\t\t\tinstance=credentials[\"IBM\"][\"instance\"])\n"
        # s+='\t\tself.backend=service.least_busy(operational=True, simulator=False)\n'
    return s

def get_executor(backend, env, noise_model, noise_model_dict=None):
    if env!="Noisy":
        exec_path = QOPS_PATH+"data/"+f"{backend.name}"+"_Executor.py"
    else:
        exec_path = QOPS_PATH+"data/"+f"{noise_model}"+"_Executor.py"
    # if not Path(exec_path).exists():
    #     return create_executor(backend, env, noise_model, noise_model_dict)
    create_executor(backend, env, noise_model, noise_model_dict)
    
    if env!="Noisy": #assuming also that all QPUs have an attribute name
        class_name = f"{backend.name}_Executor"
    else:
        class_name = f"{noise_model}_Executor"

    spec = importlib.util.spec_from_file_location(name=class_name,location=exec_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    executor = getattr(module, class_name)
    return executor()


def create_executor(backend, env, noise_model, noise_model_dict=None):
    if env!="Noisy": #assuming that all qpu backends have an attribute backend.name
        exec_path = QOPS_PATH+"data/"+f"{backend.name}"+"_Executor.py"
        class_name = f"{backend.name}_Executor"
    else:
        exec_path = QOPS_PATH+"data/"+f"{noise_model}"+"_Executor.py"
        class_name = f"{noise_model}_Executor"
    # if not Path(exec_path).exists():
        #defining the initial imports
    s = "from tools.qops.QOPS.abstract_classes import Executor\n"
    s+= "from qiskit import generate_preset_pass_manager\n"
    s+= "from qiskit_ibm_runtime.estimator import EstimatorV2 as Estimator\n"
    s+= "from qiskit_ibm_runtime import Session, EstimatorOptions\n"
    s+= "from qiskit.quantum_info import SparsePauliOp\n"
    if env=="Sim":
        s+= "from qiskit_aer import AerSimulator\n"
    elif env=="Noisy" and noise_model in FAKE_PROVIDERS:
        s+= f"from qiskit_ibm_runtime.fake_provider import {noise_model.title().replace("_","")}\n"
    elif env=="Noisy" and noise_model in NOISE_MODEL:
        s+= "import numpy as np\n"
        s+= "from qiskit_aer import AerSimulator\n"
        s+= "from qiskit_aer.noise import NoiseModel\n"
        # s+= f"from noise_models.{noise_model} import {noise_model}"
    else: #qpu
        s+=qpu_imports_executor(backend, env)
        #each qpu should have different ways to be imported
        #should create a function that distinguishes between the different login methods
    s+="\n"
    #defining the class and the respective mandatory functions
    s+=f"class {class_name}(Executor):\n"
    s+=f"\tdef __init__(self):\n"
    if env=="Sim":
        s+=f"\t\tself.backend=AerSimulator()\n"
        s+="\t\tself.backend.set_option(\"method\", \"statevector\")\n"
    elif env=="Noisy" and noise_model in FAKE_PROVIDERS:
        s+=f"\t\tself.backend={noise_model.title().replace("_","")}()\n"
    elif env=="Noisy" and noise_model in NOISE_MODEL:
        s+=f"\t\tself.backend=AerSimulator(noise_model=NoiseModel().from_dict({noise_model_dict}))\n"
    else: #qpu
        s+=qpu_for_executor(backend, env)
        pass
        #each qpu should have a different way of being called
        #similar to the other qpu case, a function should be created
    s+=f"\t\tself.pass_manager=generate_preset_pass_manager(backend=self.backend, optimization_level=3)\n"
    s+=f"\t\tself.shots=1000\n"
    s+="\n"
    s+="\tdef execute_test_cases(self, CUT, test_cases):\n"
    s+="\t\tpubs=[]\n"
    s+="\t\tfor test_case in test_cases:\n"
    s+="\t\t\tcut=CUT.copy()\n"
    s+="\t\t\tisa_qc=self.pass_manager.run(cut)\n"
    s+="\t\t\tsp = [(k,v) for k,v in test_case.items()]\n"
    s+="\t\t\tM1 = SparsePauliOp.from_list(sp)\n"
    s+="\t\t\tisa_obs = M1.apply_layout(isa_qc.layout)\n"
    s+="\t\t\tpubs.append((isa_qc, isa_obs))\n"
    s+="\n"
    if env=="Sim" or env=="Noisy":
        s+="\t\twith Session(backend=self.backend) as session:\n"
        s+="\t\t\testimator=Estimator(mode=session, options=EstimatorOptions(default_shots=self.shots))\n"
        s+="\t\t\tresults=estimator.run(pubs).result()\n"
        s+="\n"
        s+="\t\treturn [x.data.evs for x in results]"
    else: #testing for qpus
        s+="\t\t\testimator=Estimator(mode=self.backend, options=EstimatorOptions(default_shots=self.shots))\n"
        s+="\t\t\tresults=estimator.run(pubs).result()\n"
        s+="\n"
        s+="\t\treturn [x.data.evs for x in results]"

    if env!="Noisy": #assuming that all qpu backends have an attribute backend.name
        with open(QOPS_PATH+"data/"+f"{backend.name}"+"_Executor.py", "w") as f:
            f.write(s)
    else:
        with open(QOPS_PATH+"data/"+f"{noise_model}"+"_Executor.py", "w") as f:
            f.write(s)

    spec = importlib.util.spec_from_file_location(name=class_name,location=exec_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    executor = getattr(module, class_name)
    return executor()
    

def build_cps(qc, qc_name):
    cps = get_compact_program_specification_Z(qc, shots=10000)

    if not Path(QOPS_PATH+"data/").exists():
        Path(QOPS_PATH+"data/").mkdir()

    with open(QOPS_PATH+"data/"+qc_name+".json", "w") as f:
        json.dump(cps, f)

    return QOPS_PATH+"data/"+qc_name+".json"
    

def from_qops_config(ps_name):
    with open(CONFIG_QOPS, "r") as f:
        qops_config = json.load(f)

    #automatically updates the qops config file with the quantum program that is being executed
    qops_config["cpsfile"] = QOPS_PATH+"data/"+ps_name+".json"
    with open(CONFIG_QOPS, "w") as f:
        json.dump(qops_config, f, indent=4)
    
    cps = qops_config["cpsfile"]
    budget = qops_config["budget"]
    mode = qops_config["mode"]
    batch = qops_config["batch"]
    # if cps is None or not Path(cps).exists():
    #     cps = build_cps(qc, qc_name)
    #     qops_config["cpsfile"] = cps
    #     with open(CONFIG_QOPS, "w") as f:
    #         json.dump(qops_config, f, indent=4)
    return cps, budget, mode, batch

def exec_qops(input_circuit_path, 
              ps_path,
              output=None,
              threshold=None, 
              backend=None, 
              env=None,
              noise_model=None,
              output_folder=None,
              noise_model_dict=None):

    qc_name = input_circuit_path.split('/')[-1].replace(".qasm","")
    qc = QuantumCircuit.from_qasm_file(input_circuit_path)    
    
    if not Path(QOPS_PATH+"data/").exists():
        Path(QOPS_PATH+"data/").mkdir()
    # if not Path("./data/results/qops").exists():
    #     Path("./data/results/qops").mkdir()
    # if not Path(f"./data/results/qops/{qc_name}").exists():
    #     Path(f"./data/results/qops/{qc_name}").mkdir()

    ps_name = ps_path.split('/')[-1].replace(".json","")
    cps, budget, mode, batch = from_qops_config(ps_name)
    
    with open(cps, "r") as f:
        cps_file = json.load(f)

    executor = get_executor(backend, env, noise_model, noise_model_dict)

    # print(f"+++QOPS output folder: {output_folder}+++       {Path(output_folder).exists()}")
    ct = Circuit_Tester(
        CUT=qc,
        CPS=cps_file,
        executor=executor,
        threshold=threshold,
        budget=budget,
        mode=mode,
        batch=batch,
        output=output_folder+"/"+qc_name+".txt"
        # output=output+"qops/"+qc_name+".txt"
    )

    result = ct.run_randomsearch()
    print(result["Max Diff"], result["Max Diff. Test Case"])

# print("AerSimulator")
# exec_qops("./data/qc/ent.qasm", "./data/results/", 0.01, AerSimulator(), "Sim")
# print()
# print("FakeAlgiers")
# exec_qops("./data/qc/ent.qasm", "./data/results/", 0.01, FakeAlgiers(), "Noisy")

