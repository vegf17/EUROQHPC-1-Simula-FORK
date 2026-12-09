from qaas.client import QProvider, QBackend, QJob
from iqm.qiskit_iqm import  transpile_to_IQM


from qiskit import transpile

from qiskit_aer import AerSimulator
from qiskit.quantum_info import SparsePauliOp, partial_trace
from qiskit.primitives import StatevectorEstimator, BackendEstimatorV2
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import SamplerV2, EstimatorV2, EstimatorOptions

def execute_circuits(circuits, shots, environment, output_type, backend):
    results = {}
    if environment == 'Sim':
        if output_type == 'Exp':
            estimator = StatevectorEstimator()

            for tc_name, circuit in circuits.items():
                obs = SparsePauliOp("Z"* circuit.num_qubits)

                # Run the job
                job = estimator.run([(circuit, obs)])
                result = job.result()[0].data.evs

                results[tc_name] = float(result)
        else:
            backend = AerSimulator(method='statevector')
            transpiled_circuits = transpile(list(circuits.values()), backend)
            results = backend.run(transpiled_circuits, shots=shots, seed_simulator=42).result()

    elif "Noisy" in environment:
        #print("Executing noisy simulation")
        noise_sim = backend
        pm = generate_preset_pass_manager(
            optimization_level=0,
            backend=backend,
            seed_transpiler=42
        )
        if "Exp" in output_type:
            noise_estimator = BackendEstimatorV2(backend=noise_sim)
            for tc_name, circuit in circuits.items():
                obs = SparsePauliOp("Z"*circuit.num_qubits)
                transpiled_qc = pm.run(circuit)
                transpiled_obs = obs.apply_layout(transpiled_qc.layout)

                pub = (transpiled_qc, transpiled_obs)
                job = noise_estimator.run([pub])
                result = job.result()[0].data.evs

                results[tc_name] = float(result)
        elif "Prob" in output_type:
            noise_isa = pm.run(list(circuits.values()))
            job = backend.run(noise_isa, shots=shots)
            results = job.result()
        else:
            noise_sim.set_options(method="density_matrix")
            transpiled_qc = pm.run(list(circuits.values()))
            for trans_qc in transpiled_qc:
                trans_qc.save_density_matrix()
            job = noise_sim.run(transpiled_qc)
            results = job.result()

    else: #Real quantum computer
        print(f"Executing on {environment}")
        if "IBM" in environment:
            pm = generate_preset_pass_manager(backend=backend, optimization_level=0)
            if "Exp" in output_type:
                for tc_name, circuit in circuits.items():
                    qpu_estimator = EstimatorV2(mode=backend, options=EstimatorOptions(default_shots=5000))
                    obs = SparsePauliOp("Z"*circuit.num_qubits)
                    transpiled_qc = pm.run(circuit)
                    transpiled_obs = obs.apply_layout(transpiled_qc.layout)

                    pub = (transpiled_qc, transpiled_obs)
                    job = qpu_estimator.run([pub]) 
                    results["IBM_"+str(job.job_id())] = float(job.result()[0].data.evs)

            elif "Prob" in output_type:
                qpu_isa = pm.run(list(circuits.values()))
                qpu_sampler = SamplerV2(mode=backend)
                job = qpu_sampler.run(qpu_isa)
                results["IBM_"+str(job.job_id())] = job.result()[0].data
                # for k,v in job.result()[0].data.items():
                #     # print(f"{k} --> {v.get_counts()}")
                #     results["IBM_"+str(k)+"_"+str(job.job_id())] = v.get_counts()
                #print(job.result()[0].data.c.get_counts()) #the "c" may cause problems in the future
                #result["Prob"]["IBM_"+str(job.job_id())] = job.result()[0].data.c.get_counts()
            else:
                print("The retrieval of a density matrix from a real quantum computer is yet to be implemented")

    # elif environment == 'VLQ':
    #     results = {}
    #     provider = QProvider(token, project)
    #     backend: QBackend = provider.get_backend(resource)
    #     # Transpile circuit
    #     for name, circuit in circuits.items():
    #         transpiled_circuit = transpile_to_IQM(circuit, backend)
    #         results[name] = backend.run(transpiled_circuit, shots=shots).result().get_counts()

    return results

def get_outputs(circuits, outputs, output_type, environment):
    results = {}
    if output_type == 'State':
        if environment=="Sim":
            for key, value in circuits.items():
                results[key] = outputs.get_statevector(value).data
        elif environment=="Noisy":
            for key, value in circuits.items():
                results[key] = outputs.data(value)["density_matrix"]
    elif output_type == 'Exp':
        results = outputs
    else:
        if environment in ["Sim", "Noisy"]:
            for key, value in circuits.items():
                results[key] = outputs.get_counts(value)
        else: #IBM real qpu (perhaps need to change this for other qpus)
            print(f"outputs:\n{outputs}")
            for key, value in outputs.items():
                for k_,v_ in value.items():
                    results[key] = v_.get_counts()

    return results