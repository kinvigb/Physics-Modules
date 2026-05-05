import random
import numpy as np
import math
import random

def pl_numbers(n):
    if n <= 0:
        return 1 
    elif n == 1:
        return 1
    else:
        return 2*pl_numbers(n-1) + pl_numbers(n-2)

def fibonacci(n):
    if n <= 0:
        return 1 
    elif n == 1:
        return 1
    else:
        return fibonacci(n-1) + fibonacci (n-2)

def qc_gm(length,f0='B'):
    structure = [f0]
    for i in range(length):
        fo = structure[i]
        fn = ''.join(['AB' if ch == 'A' else 'A' for ch in fo])
        structure.append(fn)
    return structure

def qc_sm(length,f0='B'):
    structure = [f0]
    for i in range(length):
        fo = structure[i]
        fn = ''.join(['AAB' if ch == 'A' else 'A' for ch in fo])
        structure.append(fn)
    return structure

def qc_np(length,f0='B'):
    structure = [f0]
    for i in range(length):
        fo = structure[i]
        fn = ''.join(['ABBB' if ch == 'A' else 'A' for ch in fo])
        structure.append(fn)
    return structure
        
def rand(length):
    length = int(round((1 / np.sqrt(5)) * (((1 + np.sqrt(5)) / 2) ** (length + 1) - ((1 - np.sqrt(5)) / 2) ** (length + 1))))
    structure = [random.choice(['A', 'B']) for _ in range(length)]
    structure = [''.join(structure)]
    return structure

def rand_L(length):
    structure = [random.choice(['A', 'B']) for _ in range(length)]
    structure = [''.join(structure)]
    return structure

def block_rand(length, blocks = ['ABA', 'ABAAB']):
    chain = ""
    while len(chain) < length:
        chain += random.choice(blocks)
    return [chain[:length]]
    
def cst(length):
    length = int(round((1 / np.sqrt(5)) * (((1 + np.sqrt(5)) / 2) ** (length + 1) - ((1 - np.sqrt(5)) / 2) ** (length + 1))))
    structure = ['A' * length]
    return structure
    
def periodic(length):
    length = int(round((1 / np.sqrt(5)) * (((1 + np.sqrt(5)) / 2) ** (length + 1) - ((1 - np.sqrt(5)) / 2) ** (length + 1))))
    structure = ['AB' * (length//2)] if length % 2 == 0 else ['AB' * (length//2) + 'A']
    return structure

def block_periodic(length, block):
    block_length = len(block)
    int_multiplier = int(np.ceil(length/block_length))
    structure = [block * int_multiplier]
    return structure[:length]

def random_swap(input_list, swap_count, rev_flip=True):
    # Return immediately if no swaps needed
    if swap_count == 0:
        return input_list
    if swap_count > len(input_list[0]) and rev_flip == False:
        raise ValueError("Swap count cannot be larger than structure size while rev_flip is False")
        
    input_string = input_list[0]
    input_chars = list(input_string)
    indices_a = [i for i, x in enumerate(input_chars) if x == 'A']
    indices_b = [i for i, x in enumerate(input_chars) if x == 'B']

    for _ in range(swap_count):
        if not indices_a and not indices_b:
            break
        if indices_a and indices_b:
            swap_a_to_b = random.choice([True, False])
        elif indices_a:
            swap_a_to_b = True
        else:
            swap_a_to_b = False

        if swap_a_to_b:
            index_to_swap = random.choice(indices_a)
            input_chars[index_to_swap] = 'B'
            indices_a.remove(index_to_swap)
            if rev_flip:
                indices_b.append(index_to_swap)
        else:
            index_to_swap = random.choice(indices_b)
            input_chars[index_to_swap] = 'A'
            indices_b.remove(index_to_swap)
            if rev_flip:
                indices_a.append(index_to_swap)

    return [''.join(input_chars)]

def random_swap_c(input_list, swap_count):
    if swap_count == 0:
        return input_list

    input_string = input_list[0]
    input_chars = list(input_string)
    
    letters = ['A', 'B', 'C']
    
    for _ in range(swap_count):
        idx = random.randrange(len(input_chars))
        new_char = random.choice([c for c in letters if c != input_chars[idx]])
        input_chars[idx] = new_char

    return [''.join(input_chars)]


def phason_flip(input_list, sym_pres, flip_count, is_looped=False, rev_flip=True, DEBUG=False):
    """
    Performs conditional swaps of 'A's and 'B's, with optional circular logic.
    (Docstring preserved as original)
    """

    if flip_count == 0:
        return input_list
        
    # Minor fix: check len of the string, not the list containing the string
    if flip_count > len(input_list[0]) and not rev_flip:
        raise ValueError("Swap count cannot be larger than structure size while rev_flip is False")
        
    if not input_list or not input_list[0]:
        print("Warning: Input list is empty or contains an empty string.")
        return []
        
    max_retries = 1000
    
    for attempt in range(max_retries):
        # Move string-to-list conversion OUTSIDE the flip loop
        chars = list(input_list[0])
        n = len(chars)
        last_chosen_index = []
        used_indices_set = set() # Optimization: O(1) lookups for rev_flip=False
        flips_done = 0
        
        for _ in range(flip_count):
            potential_swap_indices = []
            for i in range(n - 1):
                if chars[i] != chars[i+1]:
                    potential_swap_indices.append(i)

            if is_looped and n > 1 and chars[n-1] != chars[0]:
                potential_swap_indices.append(n-1)

            if not potential_swap_indices:
                break 

            valid_swap_indices = []
            for index in potential_swap_indices:
                if not rev_flip and index in used_indices_set:
                    continue
                
                idx1 = index
                idx2 = 0 if (is_looped and index == n - 1) else index + 1
                
                # OPTIMIZATION: Swap in-place instead of copying the list
                chars[idx1], chars[idx2] = chars[idx2], chars[idx1]
                
                has_pattern = False
                for idx in (idx1, idx2):
                    c = chars[idx]
                    if c == "B":
                        if is_looped and n >= 2:
                            if chars[(idx - 1) % n] == "B" or chars[(idx + 1) % n] == "B":
                                has_pattern = True
                        else:
                            if (idx > 0 and chars[idx - 1] == "B") or (idx < n - 1 and chars[idx + 1] == "B"):
                                has_pattern = True
                    elif c == "A":
                        if is_looped and n >= 3:
                            if (chars[(idx - 2) % n] == "A" and chars[(idx - 1) % n] == "A") or \
                               (chars[(idx - 1) % n] == "A" and chars[(idx + 1) % n] == "A") or \
                               (chars[(idx + 1) % n] == "A" and chars[(idx + 2) % n] == "A"):
                                has_pattern = True
                        else:
                            if (idx >= 2 and chars[idx - 2] == "A" and chars[idx - 1] == "A") or \
                               (idx >= 1 and idx < n - 1 and chars[idx - 1] == "A" and chars[idx + 1] == "A") or \
                               (idx < n - 2 and chars[idx + 1] == "A" and chars[idx + 2] == "A"):
                                has_pattern = True
                    
                    if has_pattern:
                        break # Optimization: stop checking if we already found a violation

                # OPTIMIZATION: Revert the in-place swap
                chars[idx1], chars[idx2] = chars[idx2], chars[idx1]
                
                if (sym_pres and not has_pattern) or (not sym_pres and has_pattern):
                    valid_swap_indices.append(index)
            
            if valid_swap_indices:
                chosen_index = random.choice(valid_swap_indices)
                last_chosen_index.append(chosen_index)
                
                if not rev_flip:
                    used_indices_set.add(chosen_index)
                
                # Perform the actual chosen swap permanently for this step
                idx1 = chosen_index
                idx2 = 0 if (is_looped and chosen_index == n - 1) else chosen_index + 1
                chars[idx1], chars[idx2] = chars[idx2], chars[idx1]
                
                flips_done += 1
            else:
                break 
        
        if flips_done == flip_count:
            # Reconstruct the string only ONCE at the very end
            current_string = "".join(chars)
            
            if DEBUG:
                return [current_string], valid_swap_indices, last_chosen_index
            else:
                return [current_string]
    
    raise RuntimeError(f"Error: Could not complete {flip_count} flips after {max_retries} attempts due to constraints.")
    

def get_translated_strings(base_string, target_flips):
    """
    Generates all valid Fibonacci approximant strings from a phase translation
    that are exactly `target_flips` away from the provided `base_string`.

    Args:
        base_string (str): The pure Fibonacci sequence string (e.g., 'ABAABABA').
        target_flips (int): The desired number of phason flips (distance).

    Returns:
        list: A unique list of strings that match the target flip distance.
    """
    N = len(base_string)
    tau = (1 + math.sqrt(5)) / 2
    
    # 1. Find the critical phase boundaries where the selection line changes
    phi_criticals = []
    for k in range(1, N + 2):
        phi_criticals.append((-k / tau) % 1.0)
    phi_criticals.extend([0.0, 1.0])
    
    # Sort and remove duplicates to define discrete phase intervals
    phi_criticals = sorted(list(set(phi_criticals)))
    
    valid_strings = []
    base_A_count = base_string.count('A')
    
    # 2. Test the structural projection at the midpoint of each phase interval
    for i in range(len(phi_criticals) - 1):
        phi = (phi_criticals[i] + phi_criticals[i+1]) / 2.0
        
        # Build the string for this specific translation phase
        current_string = ""
        for n in range(1, N + 1):
            hop = math.floor((n + 1) / tau + phi) - math.floor(n / tau + phi)
            current_string += "A" if hop == 1 else "B"
        
        # 3. Filter strings exactly matching the target distance and composition
        if current_string.count('A') == base_A_count:
            mismatches = sum(1 for c1, c2 in zip(base_string, current_string) if c1 != c2)
            num_flips = mismatches // 2
            
            if num_flips == target_flips:
                valid_strings.append(current_string)
                
    # Return unique strings only
    return list(set(valid_strings))









