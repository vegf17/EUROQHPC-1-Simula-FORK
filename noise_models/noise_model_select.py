from pathlib import Path

from qiskit import QuantumCircuit

from noise_models import (
    vlq,
    fake_perth,
    depolarizing
)

NOISE_MODEL_PATH = Path("./noise_models")

#returns the results of evaluating qc in the choosen noise model
def select_noise_model(noise_model:str, qc:QuantumCircuit, shots:int) -> dict:
    if "vlq" in noise_model:
        return vlq.run(qc, shots)

    elif "fake_perth" in noise_model:
        return fake_perth.run(qc, shots)

    else:
        raise ValueError("The noisy model is not instantiated")


def sel_noise_model(noise_model:str):
    if "fake_perth" in noise_model:
        return fake_perth.noisy_sim()

    if "depolarizing" in noise_model:
        return depolarizing.depolarizing()

    else:
        raise ValueError("The noisy model is not instantiated")
        
