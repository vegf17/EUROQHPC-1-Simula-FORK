import json
import numpy as np
from pathlib import Path

import h5py

from noise_models.noise_model_select import sel_noise_model

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, DensityMatrix, SparsePauliOp, partial_trace
from qiskit_aer import AerSimulator
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime.fake_provider import FakePerth

"""
The program specification file that is created under noise models, takes into account noise involved in the initialisation of the input state as well as the execution of the quantum circuit; it doesn't take into consideration noise related with measurement (readout noise)
The noisy program specification is created under a noise model, hence its aim is to allow us to kill mutants under such noise model (however, dunno if this approach is the correct one or not)
"""

#generate a program specification for all possible classical inputs and prints the output in a given file
def generate_ps(qc_file:str, ps:str, environment:str, q_in: list, noise_models:list[str]):
    """
    q_in: list composed of the path of initial quantum states, in qasm, randomly generated
    """
    qc = QuantumCircuit.from_qasm_file(qc_file)

    qc_name = qc_file.split("/")[-1]
    qc_h5 = "./data/ps/hdf5/"+qc_name.replace(".qasm",".h5")

    results = {}

    #get the measured qubits
    meas_qubits = []
    for instruction in qc.data:
        if instruction.operation.name == 'measure':
            for q in instruction.qubits:
                meas_qubits.append(qc.find_bit(q).index)

    #remove measurements to obtain a theoretical quantum state
    qc.remove_final_measurements()

    num_qubits = qc.num_qubits
    init_states = []
    for i in range(0, 2**num_qubits):
        init_states.append(np.binary_repr(i,width=num_qubits)) 

    meas_basis = ["Z", "X", "Y"]

    if "Sim" in environment:
        results["Prob"] = {}
        results["Exp"] = {}
        results["State"] = qc_h5
        with h5py.File(qc_h5, "w") as f:
            for st in init_states+q_in:
                results["Prob"][st] = {}
                results["Exp"][st] = {}
                # print(st)
                for meas in meas_basis:
                    # print(f"\t{meas}")
                    qc_meas = qc.copy()
                    # print("BEFORE ADDING MEASUREMENT")
                    # print(qc_meas)
                    # print()
                    if meas=="X":
                        for q in meas_qubits:
                            qc_meas.h(q)
                    elif meas=="Y":
                        for q in meas_qubits:
                            qc_meas.sdg(q)
                            qc_meas.h(q)
                    # print("AFTER ADDING MEASUREMENT")
                    # print(qc_meas)
                    # print()
                    #big-endian changes for IBM
                    #-----------------------
                    # state_result = Statevector.from_label(str(st)[::-1]).evolve(qc_meas)
                    # probabilities = state_result.probabilities_dict(qargs=meas_qubits[::-1])
                    #-----------------------
                    #little-endian 
                    #-----------------------
                    if "init_st_qc" not in st:
                        state_result = Statevector.from_label(str(st)).evolve(qc_meas) 
                    else: 
                        state_result = Statevector.from_instruction(QuantumCircuit.from_qasm_file(st)).evolve(qc_meas)
                    probabilities = state_result.probabilities_dict(qargs=meas_qubits)
                    #-----------------------
                    results["Prob"][st][meas] = {outcome: float(prob) for outcome, prob in probabilities.items() if prob > 1e-12}
                    
                    f.create_dataset(str(st)+"-"+meas, data=state_result.data)
                    
                    exp = state_result.expectation_value(SparsePauliOp("Z"*num_qubits))
                    results["Exp"][st][meas] = float(exp.real)
                        
        #write the ps_file
        with open(Path(ps), "w") as f:
            json.dump(results, f, indent=4)

        print(f"Created PS for {ps}")

    elif "Noisy" in environment:
        pass
        # for noise_model in noise_models:
        #     qc_name_noise = qc_name.replace(".qasm","")+f"_{noise_model}"
        #     qc_h5_noise = "./data/ps/hdf5/"+qc_name_noise+".h5"
        #     ps_noisy = str(ps).replace(".json", f"_{noise_model}.json")

        #     results = {}
        #     results["Prob"] = {}
        #     results["Exp"] = {}
        #     results["State"] = qc_h5_noise

        #     backend = sel_noise_model(noise_model)

        #     # Create simulator and pass manager once per noise model
        #     noise_sim = AerSimulator.from_backend(backend=backend, method="density_matrix")

        #     pm = generate_preset_pass_manager(optimization_level=0, backend=backend, seed_transpiler=42)

        #     with h5py.File(qc_h5_noise, "w") as f:
        #         for st in init_states:
        #             # Initialize state
        #             #big-endian changes for IBM
        #             #-----------------------
        #             # init_state = Statevector.from_label(str(st)[::-1])
        #             # init_state_qc = QuantumCircuit(qc.num_qubits, qc.num_clbits)
        #             #-----------------------
        #             #little-endian
        #             #-----------------------
        #             init_state = Statevector.from_label(str(st))
        #             init_state_qc = QuantumCircuit(qc.num_qubits, qc.num_clbits)
        #             #-----------------------

        #             init_state_qc.initialize(init_state, range(qc.num_qubits))

        #             # Append original quantum program
        #             init_state_qc.compose(qc, inplace=True)

        #             # Transpile
        #             transpiled_qc = pm.run(init_state_qc)

        #             # Save density matrix
        #             # it takes into account the noise from preparing the initial state and executing the quantum program
        #             # the readout noise is not taken into consideration here
        #             transpiled_qc.save_density_matrix()

        #             # Run noisy simulation
        #             noisy_results = noise_sim.run(transpiled_qc).result()
        #             rho = noisy_results.data(0)["density_matrix"]

        #             # Account for the qubit mapping after transpilation
        #             if transpiled_qc.layout is not None:
        #                 layout = transpiled_qc.layout.final_index_layout()
        #             else:
        #                 layout = list(range(qc.num_qubits))

        #             physical_meas_qubits = [layout[i] for i in meas_qubits]

        #             # Extract probabilities of measured qubits
        #             probabilities = rho.probabilities_dict(
        #                 qargs=physical_meas_qubits[::-1] #the output bit strings follow the order in meas_qubits
        #             )

        #             results["Prob"][st] = {outcome: float(prob) for outcome, prob in probabilities.items() if prob > 1e-12}
                    

        #             partial_trace_qubits = [i for i in range(backend.num_qubits) if i not in layout]
        #             part_tr = partial_trace(rho,partial_trace_qubits)
        #             f.create_dataset(str(st), data=part_tr.data)

        #             obs = SparsePauliOp("Z"*num_qubits)
        #             exp = rho.expectation_value(obs, qargs=layout)
        #             results["Exp"][st] = float(exp.real)


        #     # Write noisy program specification
        #     with open(Path(ps_noisy), "w") as f:
        #         json.dump(results, f, indent=4)

        #     print(f"Created PS for {ps_noisy}")




def main(q_in:list=None):
    """
    q_in: list composed of the path of initial quantum states, in qasm, randomly generated
    """
    if not Path("./data/ps/hdf5/").exists():
        Path("./data/ps/hdf5/").mkdir()

    with open("./config.json", "r") as f:
        configs = json.load(f)

    #create specification files for a quantum circuit for all possible inputs
    qc_name = configs["input_circuit"].split("/")[-1].replace(".qasm", ".json")
    ps_name = "./data/ps/" + qc_name
    generate_ps(configs["input_circuit"], 
                ps_name, 
                configs["environment"],
                q_in,
                configs["noise_models"])

# main()