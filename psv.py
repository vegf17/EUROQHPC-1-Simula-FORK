from qiskit import QuantumCircuit, qasm2
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_aer import AerSimulator
from qiskit.quantum_info import Statevector, SparsePauliOp, partial_trace
from qiskit.primitives import StatevectorEstimator, BackendEstimatorV2
from qiskit_ibm_runtime import SamplerV2, EstimatorV2, EstimatorOptions
from qiskit.circuit.random import random_circuit

import pandas as pd
import numpy as np
import h5py
import json
import re
from pathlib import Path
import copy

import create_ps 

from init_state import build_init
from sel_qpu import login_qpu

from statistical_methods.stat_select import sta
from noise_models.noise_model_select import select_noise_model, sel_noise_model
from metrics.metrics_select import metric_sel

import circuit_preparation
import circuit_execution


###FROM ENAUT###
def save_results(results, tests, results_path, origin_file, output_folder):
    path_char = '\\'
    test_names = list(results.keys())
    result = list(results.values())

    # Create a DataFrame with one column for keys and one for values
    df_results = pd.DataFrame({
        "TestCase": test_names,
        "Result": result
    })

    test_names = list(tests.keys())
    test_content = list(tests.values())

    # Create a DataFrame with one column for keys and one for values
    df_tests = pd.DataFrame({
        "TestName": test_names,
        "Test": test_content
    })

    # Split Test column into two columns
    df_tests[["Input", "Measurement_Base"]] = df_tests["Test"].str.split("_Base_", expand=True)
    df_tests["Input"] = df_tests["Input"].str.replace("\n", "\\n")

    # Remove original column if no longer needed
    df_tests = df_tests.drop(columns=["Test"])

    # Save to CSV
    path = Path(origin_file)
    origin_file_name = path.stem
    # Path(f'{results_path}{path_char}{origin_file_name}').mkdir(parents=True, exist_ok=True)
    # df_tests.to_csv(f"{results_path}{path_char}{origin_file_name}{path_char}tests_used.csv", index=False)
    # df_results.to_csv(f"{results_path}{path_char}{origin_file_name}{path_char}execution_results.csv", index=False)
    df_tests.to_csv(f"{output_folder}/{origin_file_name}_tests_used.csv", index=False)
    df_results.to_csv(f"{output_folder}/{origin_file_name}_execution_results.csv", index=False)

def run_enaut(origin_qc,
             input_types,
             num_inputs,
             measurements,
             output_type,
             shots,
             environment, 
             backend):

    circuits, tests = circuit_preparation.prepare_circuits(origin_qc, input_types, num_inputs, measurements, output_type, environment)
    outputs = circuit_execution.execute_circuits(circuits, shots, environment, output_type, backend)
    results = circuit_execution.get_outputs(circuits, outputs, output_type, environment)
    # if environment == 'Sim':
    #     results = circuit_execution.get_outputs(circuits, outputs, output_type)
    # else:
    #     results = outputs

    return results, tests

def run_aux(origin_qc, configs, env, backend, output_folder):

    if configs["verbose"]:
        # print(" --------------------------------------------------------------------")
        print(f" Executing {configs["input_circuit"]} ")
        print("--------------------------------------------------------------------")
    results, tests = run_enaut(origin_qc, 
                                configs["input_types"], 
                                configs["num_inputs"], 
                                configs["measurements"], 
                                configs["output_type"], 
                                configs["shots"], 
                                env,
                                backend)

    if configs["verbose"]:
        print("--------------------------------------------------------------------")
        print(f"TC used in execution: ")
        print(tests)
        print("--------------------------------------------------------------------")
        print(f"Results obtained from execution: ")
        print(results)
        print("--------------------------------------------------------------------")
        print()
    if configs["save"]:
        save_results(results, tests, configs["results_path"], configs["input_circuit"], output_folder)
###FROM ENAUT###




#performs only samples of the quantum circuit
def run_circ(environment: str, 
             output_type: str,
             qc:QuantumCircuit, 
             shots:int, 
            #  noise_models:str,
             meas_qubits:list,
             backend) -> dict:
    result = {}
    # print(qc)
    if "Sim" in environment:
        if "Exp" in output_type:
            result["Exp"] = {}
            estimator = StatevectorEstimator()
            # qc.remove_final_measurements()
            obs = SparsePauliOp("Z"*qc.num_qubits)

            job = estimator.run([(qc, obs)])
            result["Exp"] = float(job.result()[0].data.evs)
        else:
            backend.method = "statevector"
            pm = generate_preset_pass_manager(backend=backend, 
                                            optimization_level=0,
                                            seed_transpiler=42)
            if "Prob" in output_type:
                result["Prob"] = {}
                isa = pm.run(qc)
                job = backend.run(isa, shots=shots)
                result["Prob"] = job.result().get_counts()
            else: #the output type is State
                # qc.remove_final_measurements()
                isa = pm.run(qc)
                isa.save_statevector()
                job = backend.run(isa)
                result["State"] = job.result().get_statevector().data

    elif "Noisy" in environment:
        #print("Executing noisy simulation")
        noise_sim = backend
        pm = generate_preset_pass_manager(
            optimization_level=0,
            backend=backend,
            seed_transpiler=42
        )
        result = {}
        if "Exp" in output_type:
            result["Exp"] = {}
            noise_estimator = BackendEstimatorV2(backend=noise_sim)
            # qc.remove_final_measurements()
            obs = SparsePauliOp("Z"*qc.num_qubits)
            transpiled_qc = pm.run(qc)
            transpiled_obs = obs.apply_layout(transpiled_qc.layout)

            pub = (transpiled_qc, transpiled_obs)
            job = noise_estimator.run([pub])
            result["Exp"] = float(job.result()[0].data.evs)
        elif "Prob" in output_type:
            result["Prob"] = {}
            noise_isa = pm.run(qc)
            job = backend.run(noise_isa, shots=shots)
            result["Prob"] = job.result().get_counts()
        else:
            # qc.remove_final_measurements()
            noise_sim.set_options(method="density_matrix")
            transpiled_qc = pm.run(qc)
            transpiled_qc.save_density_matrix()
            # print(transpiled_qc.layout)
            job = noise_sim.run(transpiled_qc)
            rho = job.result().data()["density_matrix"]
            layout = transpiled_qc.layout.final_index_layout() if transpiled_qc.layout is not None else list(range(qc.num_qubits))
            physical_meas_qubits = [layout[i] for i in meas_qubits]
            # partial_trace_qubits = [i for i in range(backend.num_qubits) if i not in physical_meas_qubits]
            partial_trace_qubits = [i for i in range(rho.num_qubits) if i not in physical_meas_qubits]
            partial_rho = partial_trace(rho, partial_trace_qubits)
            # print(f"meas_qubits: {meas_qubits}")
            # print(f"partial_trace_qubits: {partial_trace_qubits}")
            # print(f"rho:\n{rho}")
            # print(f"partial_rho:\n{partial_rho}")
            result["State"] = partial_rho.data

    else: #Real quantum computer
        print(f"Executing on {environment}")
        if "IBM" in environment:
            # backend = login_qpu(environment)
            pm = generate_preset_pass_manager(backend=backend, optimization_level=0)
            result = {}
            if "Exp" in output_type:
                result["Exp"] = {}
                qpu_estimator = EstimatorV2(mode=backend, options=EstimatorOptions(default_shots=5000))
                obs = SparsePauliOp("Z"*qc.num_qubits)
                transpiled_qc = pm.run(qc)
                transpiled_obs = obs.apply_layout(transpiled_qc.layout)

                pub = (transpiled_qc, transpiled_obs)
                job = qpu_estimator.run([pub]) 
                result["Exp"]["IBM_"+str(job.job_id())] = float(job.result()[0].data.evs)

            elif "Prob" in output_type:
                result["Prob"] = {}
                qpu_isa = pm.run(qc)
                qpu_sampler = SamplerV2(mode=backend)
                job = qpu_sampler.run([qpu_isa])
                for k,v in job.result()[0].data.items():
                    # print(f"{k} --> {v.get_counts()}")
                    result["Prob"]["IBM_"+str(k)+"_"+str(job.job_id())] = v.get_counts()
                #print(job.result()[0].data.c.get_counts()) #the "c" may cause problems in the future
                #result["Prob"]["IBM_"+str(job.job_id())] = job.result()[0].data.c.get_counts()
            else:
                print("The retrieval of a density matrix from a real quantum computer is yet to be implemented")
    return result

#Wrong output oracle assessment
def woo(ps:dict,
        ps_file_path:str, 
        in_state:str,
        result:dict,
        meas_basis:str):
    results = {}
    name = re.split(r'\.|/',ps_file_path)[-2]
    results[name] = {}
    # print(result)
    for k,v in ps.items():
        if in_state==k:
            # print(f"k={k} --> {v[meas_basis].keys()}")
            # print(f"k={k} --> {v}")
            for k_, _ in result.items():
                if not k_ in v[meas_basis].keys(): #stops on the first false
                    results[name][k_] = "Fail"
                    return ("Fail", results)
                else: 
                    results[name][k_] = "Pass"
    return ("Pass", results)

#oracle assessment
def oracle_assessment(environment:str,
                      output_type: str,
                      in_state: str,
                      shots: int, 
                      ps_file:str, 
                      woo_bool: bool, 
                      stat_method: list,
                      metric_method: list,
                      stopatff: bool,
                      threshold: float,
                      result: dict,
                      meas_basis: str) -> dict:
    with open(ps_file, "r") as f:
        ps = json.load(f)

    results = {}
    if "Prob" in output_type:
        print("====Oracle assessment for Prob")
        if stopatff==False: #in this branch we run everything
            if woo_bool==True:
                print("\tExecuting WOO")
                results["WOO"] = woo(ps["Prob"], ps_file, in_state, result["Prob"], meas_basis)
            for stat in stat_method:
                print(f"\tExecuting {stat}")
                results[stat] = sta(stat, ps["Prob"], in_state, shots, result["Prob"], threshold, meas_basis)
            for met in metric_method:
                print(f"\tExecuting {met}")
                results[met] = metric_sel(environment, output_type, met, ps["Prob"], in_state, shots, result["Prob"], threshold, meas_basis)
        else: #in this branch we stop at the first failure
            print("====Oracle assessment for Prob")
            if woo_bool==True:
                print("\tExecuting WOO")
                results["WOO"] = woo(ps["Prob"], ps_file, in_state, result["Prob"], meas_basis)
                if False in results["WOO"]:
                    return results
            for stat in stat_method:
                print(f"\tExecuting {stat}")
                results[stat] = sta(stat, ps["Prob"], in_state, shots, result["Prob"], threshold, meas_basis)
                if results[stat] is not None and results[stat][0]=="Fail":
                    return results
            for met in metric_method:
                print(f"\tExecuting {met}")
                results[met] = metric_sel(environment, output_type, met, ps["Prob"], in_state, shots, result["Prob"], threshold, meas_basis)
                if results[met] is not None and results[met][0]=="Fail":
                    return results
        return results
    elif "State" in output_type:
        print("====Oracle assessment for State")
        if stopatff==False: #run everything
            for k in result:
                #result[k] is a state
                # print(f"Oracle assessment of {k}")
                for met in metric_method:
                    print(f"Executing {met}")
                    results[met] = metric_sel(environment, output_type, met, ps["State"], in_state, shots, result[k], threshold, meas_basis)
        else: #run until the first failure
            print("====Oracle assessment for State")
            for k in result:
                # print(f"Oracle assessment of {k}")
                for met in metric_method:
                    print(f"Executing {met}")
                    results[met] = metric_sel(environment, output_type, met, ps["State"], in_state, shots, result[k], threshold, meas_basis)
                    if results[met][0]=="Fail":
                        break
        return results
    else:
        print("====Oracle assessment with expectation values will soon be added")
        results["test"] = result
        return results


def psv(configs:dict, env:str, backend, noise_model):
    """
    configs: dictionary with the configurations of config.json in tool_model folder
    """
    #string identifier of results storage folder
    psv_results_folder = f"{configs["results_path"]}psv/"
    #create a folder to store the results of PSV
    if not Path(psv_results_folder).exists():
        Path(psv_results_folder).mkdir()
    #for each environment, noise model, and qpu a folder is created
    if env!="Noisy":
        if not Path(psv_results_folder, env, backend.name).exists():
            Path(psv_results_folder, env, backend.name).mkdir(parents=True)
        output_folder = f"{psv_results_folder}{env}/{backend.name}"
    else:
        if not Path(psv_results_folder, env, noise_model).exists():
            Path(psv_results_folder, env, noise_model).mkdir(parents=True)
        output_folder = f"{psv_results_folder}{env}/{noise_model}"
    
            
    #get quantum circuit
    # print(configs["input_circuit"])
    qc_og = QuantumCircuit.from_qasm_file(configs["input_circuit"])
    #get the measured qubits
    meas_qubits = []
    for instruction in qc_og.data:
        if instruction.operation.name == 'measure':
            for q in instruction.qubits:
                meas_qubits.append(qc_og.find_bit(q).index)
    
    qc_og.remove_final_measurements()

    #if "num_q_inputs" exists or is greater than zero then create a folder, generate the random initial states, and save them, in qasm2 format, in the created folder
    #string to identify where these circuits are stored
    init_st_qc_folder = "./data/qc/init_state/"
    quantum_input_path = []
    quantum_input = []
    if "num_q_inputs" in configs and configs["num_q_inputs"]>0:
        if not Path(init_st_qc_folder).exists():
            Path(init_st_qc_folder).mkdir()
        else: 
            pass
            #delete all previous files (consider the case where the previous iterations requested more inputs than the current one)
            for file in Path(init_st_qc_folder).iterdir():
                file.unlink()
                # quantum_input_path.append(f"./{str(file)}")
            #create new files
            for i in range(configs["num_q_inputs"]):
                init_st_qc = random_circuit(num_qubits=qc_og.num_qubits, depth=2, measure=False)
                with open(f"{init_st_qc_folder}init_st_qc_{i}", "w") as f:
                    #appends the location of the quantum circuit
                    quantum_input_path.append(f"{init_st_qc_folder}init_st_qc_{i}")
                    #appends the quantum circuit
                    quantum_input.append(init_st_qc)
                    f.write(str(qasm2.dumps(init_st_qc)))
        #here check if oracle assessment is True: if so, create the program specification
        if "oracle_assessment" in configs and configs["oracle_assessment"]==True:
            if ("oracle_assessment_settings" in configs and 
                not "_mut_" in configs["input_circuit"].split("/")[-1]):
                print(f"Creating a program specification file for {configs["input_circuit"].split("/")[-1]} because of the presence of quantum states")
                create_ps.main(quantum_input_path)
                # ps_name = configs["input_circuit"].replace(".qasm", ".json").replace("/qc/","/ps/")
                qc_name = configs["input_circuit"].split("/")[-1].replace(".qasm", ".json")
                ps_name = "./data/ps/" + qc_name
                configs["oracle_assessment_settings"]["program_specification"] = ps_name
                with open("config.json", "w") as f:
                    json.dump(configs, f, indent=4)


    result_run_circ = {}
    # if "input_states" are given, and it is not an empty list, then they have precedence over "input_types"
    # if "input_state" in configs and configs["input_state"]:
    for in_state in configs["input_state"]+quantum_input_path:
        print(f"==Initial state: {in_state}")
        result_run_circ[in_state] = {}
        for meas_basis in configs["measurements"]:
            print(f"===Measurement basis: {meas_basis}")  
            #creates a copy of the original quantum circuit
            qc=qc_og.copy()
            #buils the initial state quantum circuit
            qc_init = build_init(in_state)


            print("INITIAL STATE")
            print(qc_init)
            print()

            #prefix qc_init to qc
            if "init_st_qc" not in in_state and len(in_state)!= qc.num_qubits:
                raise ValueError(f"./psv.py -> psv: The number of input states {len(in_state)} is different than the number of qubits in the quantum circuit {qc.num_qubits}")
            else:
                qc = qc_init.compose(qc)

            # print("AFTER ADDING INITIAL STATE")
            # print(qc)
            # print()

            # print("BEFORE ADDING MEASUREMENT")
            # print(qc)
            # print()

            #applies the necessary changes to perform measurements in the X and Y basis, whenever needed
            qc_meas = circuit_preparation.addMeasurements(qc, meas_basis, configs["output_type"], 0)

            # print("AFTER ADDING MEASUREMENT")
            # print(qc_meas)
            # print()

            #execute the quantum circuit and get the results
            result_run_circ[in_state][meas_basis] = run_circ(env, 
                                    configs["output_type"],
                                    qc_meas, 
                                    configs["shots"],
                                    # configs["noise_models"],
                                    meas_qubits,
                                    backend)

            #perform oracle assessment
            if "oracle_assessment" in configs and configs["oracle_assessment"]==True:
                if "oracle_assessment_settings" in configs:
                    #create a program specification file if it doesn't exist 
                    if (configs["oracle_assessment_settings"]["program_specification"] is None or 
                        not Path(configs["oracle_assessment_settings"]["program_specification"]).exists() or
                        not "_mut_" in configs["input_circuit"].split("/")[-1]):
                        print(f"Creating a program specification file for {configs["input_circuit"].split("/")[-1]}")
                        create_ps.main(quantum_input_path)
                        # ps_name = configs["input_circuit"].replace(".qasm", ".json").replace("/qc/","/ps/")
                        qc_name = configs["input_circuit"].split("/")[-1].replace(".qasm", ".json")
                        ps_name = "./data/ps/" + qc_name
                        configs["oracle_assessment_settings"]["program_specification"] = ps_name
                        with open("config.json", "w") as f:
                            json.dump(configs, f, indent=4)


                    #since with real QPUs we want to store the string that allows us to fetch the results whenever we want, we need to manipulate a little bit the resultant dictionary to be in accordance with the remaining environments
                    if env!="Sim" and env!="Noisy": #then we have a real qpu
                        # print(f"result_run_circ:\n{result_run_circ}")
                        result_run_circ_copy = copy.deepcopy(result_run_circ)
                        for k,v in result_run_circ_copy[in_state][meas_basis].items():
                            for k_,v_ in result_run_circ_copy[in_state][meas_basis][k].items():
                                result_run_circ_copy[in_state][meas_basis][k] = v_

                        # print(f"result_run_circ_copy:\n{result_run_circ_copy}")
                    
                    #oracle assessment
                    # print(configs["oracle_assessment_settings"]["program_specification"])
                    result = oracle_assessment(
                        environment=env,
                        output_type=configs["output_type"],
                        in_state=in_state, 
                        shots=configs["shots"],
                        ps_file=configs["oracle_assessment_settings"]["program_specification"], 
                        woo_bool=configs["oracle_assessment_settings"]["WOO"], 
                        stat_method=configs["oracle_assessment_settings"]["statistical_methods"],
                        metric_method=configs["oracle_assessment_settings"]["comparison_metrics"],
                        stopatff=configs["oracle_assessment_settings"]["stopAtFF"],
                        threshold=configs["oracle_assessment_settings"]["threshold"],
                        result=result_run_circ[in_state][meas_basis] if env in ["Sim", "Noisy"] else result_run_circ_copy[in_state][meas_basis],
                        meas_basis=meas_basis)

                    for k,v in result.items():
                        print("-----------------")
                        print(k)
                        print(v)
                    print("-----------------\n\n")
                else:
                    raise ValueError("The key \"oracle_assessment_settings\" is not defined in \"config.json\"")
            else: #display the results if oracle_assessment is not present in config.json
                print("Displaying the results obtained from running the quantum test")
                print(result_run_circ)

    #name of the output file
    name_output = configs["input_circuit"].split("/")[-1].replace(".qasm",".json")

    if "State" not in configs["output_type"]:
        with open("./"+str(output_folder)+"/"+name_output, "w") as f:
            json.dump(result_run_circ, f, indent=4)
    else:
        with h5py.File("./"+str(output_folder)+"/"+name_output.replace(".json",".h5"), "w") as f:
            if env in ["Sim", "Noisy"]:
                for k, v in result_run_circ.items():
                    # print(f"{k} -> {v}")
                    for k_, v_ in v.items():
                        # print(f"\t{k_} -> {v_["State"]}")
                        f.create_dataset(k+":"+k_, data=v_["State"])
            else:
                print("With real QPUs no quantum state is retrieved, hence no file is created")
    
    #if "input_states" is not given or it is empty, then we execute the logic of Eñaut
    #note that there is only one quantum program to be executed
    # else:
    #     run_aux(qc_og, configs, env, backend, output_folder)
        