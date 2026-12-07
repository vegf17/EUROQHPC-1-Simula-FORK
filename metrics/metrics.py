from pathlib import Path

from qiskit.quantum_info import state_fidelity

import numpy as np
from scipy.linalg import sqrtm
from scipy.spatial.distance import jensenshannon

def trace_distance(truth_state, obs_state):
    sub = np.subtract(truth_state, obs_state)
    sub_dag = sub.conj().T
    mat_sqrt = sqrtm(sub_dag @ sub)
    return 0.5 * np.real(np.trace(mat_sqrt))

def fidelity(truth_state, obs_state):
    return state_fidelity(truth_state, obs_state)

def hellinger_distance(truth_dist:dict, obs_dist:dict):
    """
    It is assumed that:
    1) truth_dist and obs_dist are probability distributions whose probabilities add to one
    2) truth_dist and obs_dist have the same keys
    """
    # print(truth_dist)
    # print(obs_dist)
    ac=0
    for k in truth_dist:
        val = (np.sqrt(truth_dist[k]) - np.sqrt(obs_dist[k]))**2 
        ac+= val
    return (1/np.sqrt(2))*np.sqrt(ac)

def js_distance(truth_dist:dict, obs_dist:dict):
    """
    It is assumed that:
    1) truth_dist and obs_dist are probability distributions whose probabilities add to one
    2) truth_dist and obs_dist have the same keys
    """
    # print(truth_dist)
    # print(obs_dist)
    truth_dist_list = list(truth_dist.values())
    obs_dist_list = [obs_dist[k] for k in truth_dist]
    # print(truth_dist_list)
    # print(obs_dist_list)
    return jensenshannon(truth_dist_list, obs_dist_list, base=2)