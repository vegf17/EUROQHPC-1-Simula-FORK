from pathlib import Path

from statistical_methods.stat_meth import *

def sta(stat: str,
        ps:dict,
        in_state:str,
        shots:int,
        result:dict,
        threshold:float,
        meas_basis:str
):
    if "BIN" in stat:
        if len(result.values())==2:
            for k,v in ps.items():
                # n_qubits = len(in_state)
                # truth_value = ("0"*n_qubits)
                # print(result)
                # print(ps[in_state][meas_basis])
                truth_value = list(ps[in_state][meas_basis].keys())[0]
                # truth_value = list(result.keys())[0]
                if in_state==k:
                    bin_result = bin_test(shots, result[truth_value], ps[in_state][meas_basis][truth_value])
                    break 
            bin_result_dict = {}
            bin_result_dict["statistic"] = bin_result.statistic
            bin_result_dict["pvalue"] = bin_result.pvalue
            if bin_result.pvalue<threshold:
                return ("Fail", f"Conclusion (assuming {truth_value} to be the successful state): There is statistically significant difference from the hypothesized distribution at the {threshold*100}% significance level.\nFail to reject H0: False", bin_result_dict)
            else:
                return ("Pass", f"Conclusion (assuming {truth_value} to be the successful state): No statistically significant difference from the hypothesized distribution at the {threshold*100}% significance level.\nFail to reject H0: True", bin_result_dict)
        else:
            print("\t\tSkipped the Binomial test")
            return None

    if "MULT" in stat:
        for k,v in ps.items():
            if in_state==k:
                mult_result = mult_test(shots, ps[in_state][meas_basis], result)
                break 
        mult_result_dict = {}
        mult_result_dict["statistic"] = mult_result[0]
        mult_result_dict["pvalue"] = mult_result[1]
        if mult_result[1] is None:
            print(f"\t\tUnable to calculate the multinomial due to large numbers")
            return None
        else:
            if mult_result[1]<threshold:
                return ("Fail", f"Conclusion: There is statistically significant difference from the hypothesized distribution at the {threshold*100}% significance level.\nFail to reject H0: False", mult_result_dict)
            else:
                return ("Pass", f"Conclusion: No statistically significant difference from the hypothesized distribution at the {threshold*100}% significance level.\nFail to reject H0: True", mult_result_dict)
    
    if "CHI-SQ" in stat:
        for k,v in ps.items():
            if in_state==k:
                exp_freq_dict = {}
                for k_,v_ in v[meas_basis].items():
                    exp_freq_dict[k_] = shots*v_
                chi_squ_result = chi_square(exp_freq_dict, result)
                break 
        chi_squ_sta = chi_squ_result[0]
        chi_squ_p_value = chi_squ_result[1] 
        chi_squ_result_dict = {}
        chi_squ_result_dict["statistic"] = chi_squ_sta
        chi_squ_result_dict["pvalue"] = chi_squ_p_value
        if chi_squ_sta==float("inf"):
            return ("Fail", f"Conclusion: An outcome impossible under the null hypothesis was observed")
        else:
            if chi_squ_p_value<threshold:
                return ("Fail", f"Conclusion: There is statistically significant difference from the hypothesized distribution at the {threshold*100}% significance level.\nFail to reject H0: False",chi_squ_result_dict)
            else:
                return ("Pass", f"Conclusion: No statistically significant difference from the hypothesized distribution at the {threshold*100}% significance level.\nFail to reject H0: True",chi_squ_result_dict)

    if "G-TEST" in stat:
        for k,v in ps.items():
            if in_state==k:
                exp_freq_dict = {}
                for k_,v_ in v[meas_basis].items():
                    exp_freq_dict[k_] = shots*v_
                g_test_result = g_test(exp_freq_dict, result)
                break 
        g_test_sta = g_test_result[0]
        g_test_p_value = g_test_result[1] 
        g_test_result_dict = {}
        g_test_result_dict["statistic"] = g_test_sta
        g_test_result_dict["pvalue"] = g_test_p_value
        if g_test_sta==float("inf"):
            return ("Fail", f"Conclusion: An outcome impossible under the null hypothesis was observed")
        else:
            if g_test_p_value<threshold:
                return ("Fail", f"Conclusion: There is statistically significant difference from the hypothesized distribution at the {threshold*100}% significance level.\nFail to reject H0: False",g_test_result_dict)
            else:
                return ("Pass", f"Conclusion: No statistically significant difference from the hypothesized distribution at the {threshold*100}% significance level.\nFail to reject H0: True",g_test_result_dict)    