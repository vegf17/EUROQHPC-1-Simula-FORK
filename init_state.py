from pathlib import Path
import json

from qiskit import QuantumCircuit

def build_init(st:str) -> QuantumCircuit:
    #if the initial quantum state is a quantum circuit
    if "init_st_qc" in st:
        # print(st)
        qc = QuantumCircuit.from_qasm_file(st)
    #if the initial state is classical
    else:
        num_qubits = len(st)
        qc = QuantumCircuit(num_qubits)
        for i in range(num_qubits):
            if st[i]=="1":
                qc.x(i)
    return qc