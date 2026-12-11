from pathlib import Path
import json

from tools.quito import wrapper_quito
from tools.qucat import wrapper_qucat
from tools.qusbt import wrapper_qusbt
from tools.qops import wrapper_qops
from noise_models.noise_model_select import sel_noise_model

import create_ps 

def path_result_folder(result_path:str, tool:str, env:str, backend:str, noise_model:str):
    tool_results_folder = f"{result_path}{tool}"
    #for each environment, noise model, and qpu a folder is created
    if env!="Noisy":
        if not Path(tool_results_folder, env, backend.name).exists():
            Path(tool_results_folder, env, backend.name).mkdir(parents=True)
        output_folder = f"{tool_results_folder}/{env}/{backend.name}"
    else:
        if not Path(tool_results_folder, env, noise_model).exists():
            Path(tool_results_folder, env, noise_model).mkdir(parents=True)
        output_folder = f"{tool_results_folder}/{env}/{noise_model}"
    return output_folder


def select_tool(args, configs:dict, env:str, backend:str, noise_model, noise_model_dict=None):
    """
    tools: list that contains all the tools selected by the user
    configs: generic configurations present in config.json in the tool_model folder
    """
    #before selecting a tool, we need to make sure that we have the generic program configuration
    #the reason behind this is that, whenever the user wants to test new programs and/or does not have any program specification of a tool, we use the generic configuration file (together with another configuration file specific to the tool) to build the program specification associated to the tool
    #if there is no generic configuration file, then we need to build one
    if "oracle_assessment" in configs:
        if configs["oracle_assessment"]==True:
            if "oracle_assessment_settings" in configs:
                #create a program specification file if it doesn't exist
                if (configs["oracle_assessment_settings"]["program_specification"] is None or 
                    not Path(configs["oracle_assessment_settings"]["program_specification"]).exists() or 
                    not "_mut_" in configs["input_circuit"].split("/")[-1]):
                    print(f"Creating a program specification file for {configs["input_circuit"].split("/")[-1]}")
                    create_ps.main()
                    ps_name = configs["input_circuit"].replace(".qasm", ".json").replace("/qc/","/ps/")
                    configs["oracle_assessment_settings"]["program_specification"] = ps_name
                    with open("config.json", "w") as f:
                        json.dump(configs, f, indent=4)
                        
    print()
    if args.quito or args.a:
        output_folder = path_result_folder(configs["results_path"], "quito", env, backend, noise_model)
        print("Executing Quito")
        wrapper_quito.exec_quito(
            input_circuit_path=configs["input_circuit"],
            ps_path=configs["oracle_assessment_settings"]["program_specification"],
            output_path=configs["results_path"], 
            backend=backend,
            env=env,
            output_folder = output_folder
        )
        # print("########################################################")
        print()

    if args.qucat or args.a:
        output_folder = path_result_folder(configs["results_path"], "qucat", env, backend, noise_model)
        print("Executing QuCat")
        wrapper_qucat.exec_qucat(
            input_circuit_path=configs["input_circuit"],
            ps_path=configs["oracle_assessment_settings"]["program_specification"],
            backend=backend,
            env=env,
            output_folder=output_folder
        )
        # print("########################################################")
        print()

    if args.qusbt or args.a:
        output_folder = path_result_folder(configs["results_path"], "qusbt", env, backend, noise_model)
        print("Executing QuSBT")
        wrapper_qusbt.exec_qusbt(
            input_circuit_path=configs["input_circuit"],
            ps_path=configs["oracle_assessment_settings"]["program_specification"],
            backend=backend,
            env=env,
            output_folder=output_folder
        )
        # print("########################################################")
        print()

    if args.qops or args.a:
        output_folder = path_result_folder(configs["results_path"], "qops", env, backend, noise_model)
        print("Executing QOPS")
        wrapper_qops.exec_qops(
            input_circuit_path=configs["input_circuit"],
            ps_path=configs["oracle_assessment_settings"]["program_specification"],
            output=configs["results_path"],
            threshold=configs["oracle_assessment_settings"]["threshold"],
            backend=backend,
            env=env,
            noise_model=noise_model,
            output_folder=output_folder,
            noise_model_dict=noise_model_dict
        )
        # print("################################################################################################################")
        print()
        
