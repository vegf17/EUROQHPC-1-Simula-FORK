from types import SimpleNamespace

import pandas as pd
from pathlib import Path
import json
import argparse 
from tqdm import tqdm

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

from circuit_preparation import prepare_circuits
from circuit_execution import execute_circuits, get_outputs

# Need to install py4lexis later on
# At the moment (December 7), opencode.it4i.eu is down, don't know why
# from py4lexis.session import LexisSession


from sel_qpu import login_qpu
from noise_models.noise_model_select import sel_noise_model
from tools import tools_select
import psv    

# for the automatic generation of QOPS executor to work, the following lists need to be updated
# NOISE_MODEL, as suggested by the name, should be update to keep track of all the noise models defined by the user (the name used, should also be the name of the file and the name of the function that retrieves the noisy simulator and the noise model in a dictionary)
# FAKE_PROVIDERS, as suggested by the name, should be update to keep track of all the noisy backends that were created based on from qiskit_ibm_runtime.fake_provider import <fake_backend>
# TIP for FAKE_PROVIDERS: if the name of a fake backend is FakePerth, the respective name in the noise model section in config.json should be fake_perth (essentially, for each capital letter, excluding the first one, add a '_' and then decapitalize every capital letter)
NOISE_MODEL = ["depolarizing"]
FAKE_PROVIDERS = ["fake_perth"]

def run_tool(args, configs, env, backend, noise_model=None, noise_model_dict=None):
    if args.psv or not any(vars(args).values()):
        print("=Executing PSV")    
        psv.psv(configs, env, backend, noise_model)
        
    if any([args.quito, args.qucat, args.qusbt, args.qops]):
        print("=Executing TOOLS")
        tools_select.select_tool(args, configs, env, backend, noise_model, noise_model_dict) 

    if args.a:
        print("=Executing PSV")
        psv.psv(configs, env, backend, noise_model)
        print("=Executing TOOLS")
        tools_select.select_tool(args, configs, env, backend, noise_model, noise_model_dict)


def save_results(results, tests, results_path, origin_file):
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
    Path(f'{results_path}{path_char}{origin_file_name}').mkdir(parents=True, exist_ok=True)
    df_results.to_csv(f"{results_path}{path_char}{origin_file_name}{path_char}execution_results.csv", index=False)
    df_tests.to_csv(f"{results_path}{path_char}{origin_file_name}{path_char}tests_used.csv", index=False)


def start(args):
    #read the config file
    with open("config.json", "r") as f:
        # configs = json.load(f, object_hook=lambda d: SimpleNamespace(**d))
        configs = json.load(f)

    #create the main folder where results are stored
    if not Path(configs["results_path"]).exists():
        Path(configs["results_path"]).mkdir(parents=True)

    #create folder to store program specification
    if not Path("./data/ps/hdf5/").exists():
        Path("./data/ps/hdf5/").mkdir(parents=True)

    # it is better to only allow the input of a quantum circuit and then the user is responsible to enlarge the set of quantum circuits to run, possible with the respective program specification, then we allow a set of quantum circuits and not be able to capture all the respective program specifications
    # path = pathlib.Path(config.origin_path)
    # files = []
    # if path.is_file():
    #     # Process the single file
    #     if path.suffix == ".qasm":
    #         files.append(path)
    # elif path.is_dir():
    #     # Iterate over all .qasm files in the folder
    #     for file in path.glob("*.qasm"):
    #         files.append(file)
    # else:
    #     raise ValueError(f"Path {path} does not exist or no .qasm file was found.")

    # env_bar = tqdm(configs["environment"])
    for env in configs["environment"]:
        # env_bar.set_description(f"Environment -> {env} ")
        print(env)
        if env=="Sim":
            backend = AerSimulator()
            run_tool(args, configs, env, backend)
        
        elif env == "Noisy":
            for noise_model in configs["noise_models"]:
                print(noise_model)
                if noise_model in NOISE_MODEL:
                    backend, noise_model_dict = sel_noise_model(noise_model)
                    run_tool(args, configs, env, backend, noise_model, noise_model_dict)
                elif noise_model in FAKE_PROVIDERS:
                    backend = sel_noise_model(noise_model)
                    run_tool(args, configs, env, backend, noise_model)
        
        else: #here we know for sure that it is real QPU
            backend = login_qpu(env)
            run_tool(args, configs, env, backend)        



if __name__ == '__main__':
    path_char = '\\'

    parser = argparse.ArgumentParser(
            description=(
                "Possible command lines (when using uv; if a virtual environment is being used drop 'uv run')"
                "Primitive program: uv run main.py"
                "Quito: uv run main.py --quito"
                "QuCat: uv run main.py --qucat"
                "QuSBT: uv run main.py --qusbt"
                "QOPS: uv run main.py --qops"
                "All tools: uv run main.py -a"
            )
        )

    parser.add_argument(
        "--quito",
        action="store_true"
    )

    parser.add_argument(
        "--qucat",
        action="store_true"
    )

    parser.add_argument(
        "--qusbt",
        action="store_true"
    )
    
    parser.add_argument(
        "--qops",
        action="store_true"
    )
    
    
    parser.add_argument(
        "--psv",
        action="store_true"
    )

    parser.add_argument(
        "-a",
        action="store_true"
    )

    args = parser.parse_args()

    start(args)
