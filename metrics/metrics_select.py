from pathlib import Path 

import h5py

from metrics.metrics import *

defined_metrics = [
    "TRACE",
    "FIDELITY",
    "HELLINGER",
    "JENSEN-SHANNON"
]

def metric_sel(
        env: str,
        output_type: str,
        met: str,
        ps: dict,
        in_state: str,
        shots: int,
        result: dict,
        threshold: float
):
    if "Prob" in output_type:
        return metric_dist(met, ps, in_state, shots, result, threshold)
    elif "State" in output_type:
        return metric_state(env, met, ps, in_state, shots, result, threshold)
    else:
        print("\t\tExpectation values not yet considered")


def metric_dist(
        met: str,
        ps: str|dict,
        in_state: str,
        shots: int,
        result: dict,
        threshold: float
):
    #we need to pick the correct probability distribution from the program specification
    #furthermore, we also need to verify that the keys in the source of truth are in the observed data, and vice-versa
    #furthermore, we need to create a probability distribution for the observed data from the counts and the number of shots
    #create a probability distribution from the counts
    #furthermore, check if all the keys in obs are also in ps; if not, add the key to ps with probability 0
    obs_dist = {}
    ps_in_st = ps[in_state].copy()
    for k in result:
        obs_dist[k] = result[k]/shots
        if k not in ps_in_st.keys():
            ps_in_st[k]=0.0
    #check if all the keys in ps are in obs: if not, add the key to obs with probability zero
    for k in ps_in_st:
        if k not in obs_dist.keys():
            obs_dist[k] = 0.0

    if "HELLINGER" in met:
        hell_dist = hellinger_distance(ps_in_st, obs_dist)
        hell_dist_dict = {}
        hell_dist_dict["hell_dist"] = hell_dist
        if hell_dist < threshold:
            return ("Pass", f"The Hellinger distance is bellow the defined threshold value", hell_dist_dict)
        else:
            return ("Fail", f"The Hellinger distance is above the defined threshold value", hell_dist_dict)
    elif "JENSEN-SHANNON" in met:
        js_dist = js_distance(ps_in_st, obs_dist)
        js_dist_dict = {}
        js_dist_dict["js_dist_dist"] = js_dist
        if js_dist < threshold:
            return ("Pass", f"The Jensen-Shannon distance is bellow the defined threshold value", js_dist_dict)
        else:
            return ("Fail", f"The Jensen-Shannon distance is above the defined threshold value", js_dist_dict)
    else:
        print(f"\t\tThe metric {met} is either not defined or not suitable for Prob")



def metric_state(
        environment: str,
        met: str,
        ps: str,
        in_state: str,
        shots: int,
        result: dict,
        threshold: float
):
    if "TRACE" in met:
        if "Sim" in environment:
            # print("\t\tTrace distance is not calculated with vector quantum states")
            return(None, f"Trace distance is not calculated with vector quantum states", {})
        else:
            with h5py.File(ps, "r") as f:
                for k in f.keys():
                    if k==in_state:
                        truth_state = f[k][()] #returns a numpy array
            tr = trace_distance(truth_state, result)
            tr_met = {}
            tr_met["trace_dist"] = tr
            if tr<threshold:
                return ("Pass", f"The Trace distance is bellow the defined threshold value", tr_met)
            else:
                return ("Fail", f"The Trace distance is above the defined threshold value", tr_met)
    elif "FIDELITY" in met:
            with h5py.File(ps, "r") as f:
                for k in f.keys():
                    #print(f"{k}, {in_state} --> {k==in_state}")
                    if k==in_state:
                        truth_state = f[k][()] #returns a numpy array
                        fid = fidelity(truth_state, result)
                        fid_dict = {}
                        fid_dict["fidelity"] = fid
                        if (1-fid)<threshold:
                            return ("Pass", f"The Fidelity is bellow the defined threshold value", fid_dict)
                        else:
                            return ("Fail", f"The Fidelity is above the defined threshold value", fid_dict)
                    else:
                        return ("Fail", f"Didn't find the initial state {in_state}", {})
        
    else:
        print(f"\t\tThe metric {met} is either not defined or not suitable for States")
    