import numpy as np
import math
from itertools import combinations
from scipy.stats import binomtest, chisquare, mannwhitneyu, power_divergence

#binomial testing is not indicated for this, since we need to chose what is the success variable and the goal is to compare probability distributions
def bin_test(n: int, n_succ: int, p_succ: float):
    """
    n: total samples
    n_succ: number of successes obtained
    p_succ: theoretical probability of success
    threshold: value to be compared against the p-value

    We assume that n_succ is the number of times we obtain the zero state
    """
    return binomtest(k=n_succ, n=n, p=p_succ)

def mult_test(n:int, truth_dist:dict, obs_counts:dict):
    """
    n: total samples
    truth_dist: theoretical probability distribution
    obs_counts: dictionary composed of the outcomes with their respective counts
    """
    vec_out = list(obs_counts.keys())
    vec_out_prob = list(obs_counts[i]/n for i in obs_counts.keys())

    def exact_prob(obs_counts):
        try:
            num, den = math.factorial(n),1
            for i in vec_out:
                num *= truth_dist[i]**obs_counts[i]
                den *= math.factorial(obs_counts[i])
            return num/den
        except:
            return None

    def exact_pvalue():
        p_obs = exact_prob(obs_counts)
        p_value = 0.0
        if p_obs is None:
            return None

        k = len(vec_out)

        # Generate all count vectors summing to n
        for cuts in combinations(range(n + k - 1), k - 1):
            boundaries = (-1,) + cuts + (n + k - 1,)
            values = [
                boundaries[j+1] - boundaries[j] - 1
                for j in range(k)
            ]

            counts = dict(zip(vec_out, values))
            p = exact_prob(counts)

            if p <= p_obs * (1 + 1e-12):
                p_value += p

        return min(p_value, 1.0)    

    return (exact_prob(obs_counts), exact_pvalue()) if exact_prob(obs_counts) is None else (None, None)


def chi_square(truth_values:dict, obs_values:dict):
    """
    for this statistical method the keys in truth_values and obs_values must coincide, otherwise there will be a division by zero, which will trigger a ValueError in the function chisquare
    for such reason, we need to check if the keys in truth_values all appear in obs_values
    if not, then we don't need to execute the chi_square test
    furthermore, we assume that the program specification does not have elements with zero probability
    """
    # print()
    # print("START OF CHI-SQUARE")
    # # print(f"truth_values --> {truth_values}")
    # # print(f"obs_values --> {obs_values}")
    # # print()
    # print("Observed key length:", len(list(obs_values.keys())))
    # for k,v in obs_values.items():
    #     print(f"{k} --> {v}")
    # print()
    
    # print("True key length:", len(list(truth_values.keys())))
    # for k,v in truth_values.items():
    #     print(f"{k} --> {v}")
    
    #check if truth_values has all the values of obs_values
    for k,v in obs_values.items():
        if k not in truth_values and v>0:
            return (float("inf"), 0.0)
        
    #if obs_values does not have a value that is present in truth_values, we add it to obs_values with frequency 0
    obs_values_list=[]
    truth_values_list=[]
    for k in truth_values:
        if k in obs_values.keys():
            obs_values_list.append(obs_values[k])
        else:
            obs_values_list.append(0)
        truth_values_list.append(truth_values[k])

    # print("=== CHI-SQUARE DEBUG ===")

    # print("Observed:", obs_values_list)
    # print("True:", truth_values_list)

    # print("Observed length:", len(obs_values_list))
    # print("True length:", len(truth_values_list))

    # print("Observed shape:", np.shape(obs_values_list))
    # print("True shape:", np.shape(truth_values_list))

    return chisquare(obs_values_list, truth_values_list)


def g_test(truth_values:dict, obs_values:dict):
    """
    for this statistical method the keys of truth_values that do not appear in obs_values must be added to obs_values with probability zero, otherwise an error will appear, possibly complaining about the size of the samples being small -- this error appears in the form of verifying whether the sum of observed frequencies and theoretical frequencies respect a certain threshold
    we assume that the program specification does not have elements with zero probability
    """
    # print()
    # print("START OF G-TEST")
    # print(f"truth_values --> {truth_values}")
    # print(f"obs_values --> {obs_values}")
    #check if truth_values has all the values of obs_values
    for k,v in obs_values.items():
        if k not in truth_values and v>0:
            return (float("inf"), 0.0)
        
    #if obs_values does not have a value that is present in truth_values, we add it to obs_values with frequency 0
    obs_values_list=[]
    truth_values_list=[]
    for k in truth_values:
        if k in obs_values.keys():
            obs_values_list.append(obs_values[k])
        else:
            obs_values_list.append(0)
        truth_values_list.append(truth_values[k])
    return power_divergence(obs_values_list, truth_values_list, lambda_="log-likelihood")