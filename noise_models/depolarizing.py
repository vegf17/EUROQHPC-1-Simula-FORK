# Import from Qiskit Aer noise module
from qiskit_aer.noise import (
    NoiseModel,
    QuantumError,
    ReadoutError,
    depolarizing_error,
    pauli_error,
    thermal_relaxation_error,
)

from qiskit_aer import AerSimulator

#---Create a depolarizing noise model, which is applied to all qubits
#---this was taken from https://quantum.cloud.ibm.com/docs/en/guides/build-noise-models
def depolarizing():
    #create an empty noise model
    noise_model = NoiseModel()

    #add depolarizing error to all single qubit u1, u2, u3 gates
    error_1q = depolarizing_error(0.05, 1) 
    noise_model.add_all_qubit_quantum_error(error_1q, ["h", "x", "z", "p", "u"])
    error_2q = depolarizing_error(0.05, 2) 
    noise_model.add_all_qubit_quantum_error(error_2q, ["cx", "cz"])
    
    #prints the informations of the noise model
    # print(noise_model)

    #creates a dictionary of noise_model
    noise_model_dict = noise_model.to_dict()
    
    #creates a noisy backend with the created noise model
    noisy_backend = AerSimulator(noise_model=noise_model)
    return noisy_backend, noise_model_dict
        
