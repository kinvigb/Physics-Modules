import numpy as np



def find_ensemble_resonances_optimized(structure_ensemble, A, B, w_range, looped=False, loss=0, threshold=1e-7):
    prev_metrics = {struct: None for struct in structure_ensemble}
    all_resonance_frequencies = []

    for i, w in enumerate(w_range):
        c = np.cos(w + loss * 1j)
        s = np.sin(w + loss * 1j)
        Ta = np.array([[c, 1j * (1/A) * s], [1j * (A) * s, c]], dtype=complex)
        Tb = np.array([[c, 1j *(1/B) * s], [1j * (B) * s, c]], dtype=complex)

        for struct in structure_ensemble:
            T_total = np.eye(2, dtype=complex)
            for cable_type in struct[::-1]:
                if cable_type == 'A':
                    T_total = Ta @ T_total
                elif cable_type == 'B':
                    T_total = Tb @ T_total

            if not looped:
                current_metric = T_total[1, 0].imag
            else:
                identity_matrix = np.eye(2, dtype=complex)
                determinant = np.linalg.det(T_total - identity_matrix)
                current_metric = determinant
            
            prev_metric = prev_metrics[struct]
            
            if prev_metric is not None:
                if prev_metric * current_metric < 0 and \
                   (abs(prev_metric) > threshold or abs(current_metric) > threshold):
                    
                    if current_metric != prev_metric:
                        w_prev = w_range[i-1]
                        w_curr = w_range[i]
                        resonance_freq = w_prev - prev_metric * (w_curr - w_prev) / (current_metric - prev_metric)
                        all_resonance_frequencies.append(np.cos(resonance_freq))
                    else:
                        all_resonance_frequencies.append(np.cos(w_range[i]))

            prev_metrics[struct] = current_metric

    return sorted(list(all_resonance_frequencies))


def _loop_matrix(u, eps):
    s = np.sqrt(1.0 - eps**2 + 0j)
    T = np.eye(4, dtype=np.complex128)
    T[2, 0] = 1j * (u - abs(u) * eps) / s
    T[3, 1] = -1j * (u + abs(u) * eps) / s
    return T


def _crossed_matrix(t, d, eps):
    s = np.sqrt(1.0 - eps**2 + 0j)
    abs_diff = abs(t) - abs(d)
    chi = (abs(t) + abs(d)) / abs_diff
    sq_diff = t**2 - d**2

    # Reusable sub-terms
    a_t = t * eps / abs_diff
    a_d = d * eps / abs_diff
    b_t = 1j * t * s / sq_diff
    b_d = 1j * d * s / sq_diff
    c_t = 1j * t * (1.0 - chi * eps**2) / s
    c_d = 1j * d * (1.0 + chi * eps**2) / s

    return np.array([
        [ a_t,  a_d,  b_t,  b_d],
        [-a_d, -a_t, -b_d, -b_t],
        [ c_t, -c_d,  a_t,  a_d],
        [ c_d, -c_t, -a_d, -a_t],
    ], dtype=np.complex128)


def transfer_matrix(N, eps, u, t, d):
    """
    Computes the full 4x4 transfer matrix T_full for a Kitaev chain of N sites,
    mapping [V_in, U_in, I_in, J_in]^T -> [V_out, U_out, I_out, J_out]^T.

    Parameters
    ----------
    N : int
        Number of sites (loops) in the chain (N >= 1).
    eps : float or complex
        Dimensionless energy/frequency parameter (eps != +/- 1).
    u, t, d : float or 1D array-like
        On-site potential (tilde_mu), hopping (tilde_t), and pairing (tilde_Delta).
        Pass scalars for a uniform chain, or 1D sequences of length N (for `u`)
        and length N-1 (for `t`, `d`) for an inhomogeneous chain.
    """
    if N < 1:
        raise ValueError("Chain length N must be >= 1.")

    # Fast O(log N) path for uniform parameters
    if np.ndim(u) == 0 and np.ndim(t) == 0 and np.ndim(d) == 0:
        T_mu = _loop_matrix(u, eps)
        if N == 1:
            return T_mu
        T_c = _crossed_matrix(t, d, eps)
        return T_mu @ np.linalg.matrix_power(T_c @ T_mu, N - 1)

    # General path for site-dependent parameters
    u_arr = np.broadcast_to(np.asarray(u), (N,))
    t_arr = np.broadcast_to(np.asarray(t), (N - 1,))
    d_arr = np.broadcast_to(np.asarray(d), (N - 1,))

    T_full = _loop_matrix(u_arr[0], eps)
    for j in range(N - 1):
        T_full = _loop_matrix(u_arr[j + 1], eps) @ _crossed_matrix(t_arr[j], d_arr[j], eps) @ T_full

    return T_full