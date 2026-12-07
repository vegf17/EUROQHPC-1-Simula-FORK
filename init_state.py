from pathlib import Path
import json

from qiskit import QuantumCircuit

def build_init(st:str) -> QuantumCircuit:
    num_qubits = len(st)
    qc = QuantumCircuit(num_qubits)
    for i in range(num_qubits):
        if st[i]=="1":
            qc.x(i)
    return qc