import numpy as np
from scipy.linalg import expm
import gkls_solver
import time

# --- System Parameters ---
N = 30
omega = 0.2
delta_t = 0.001
iterations = 100

# --- Step A: Mock Data Generation ---
# Symmetric Dual-Covariance Matrix (Sigma)
Sigma = np.random.rand(N, N)
Sigma = (Sigma + Sigma.T) / 2
np.fill_diagonal(Sigma, 0)

# Utility Vector (u)
u = np.random.rand(N)

# Initial Density Matrix (rho_0) - Pure state on path 0
rho_0 = np.zeros((N, N), dtype=complex)
rho_0[0, 0] = 1.0 + 0j

# --- Step B: Python Reference Implementation (SciPy) ---
def python_evolve(rho, u, Sigma, omega, dt):
    # Hamiltonian Construction
    H = -Sigma + np.diag(u)
    V = expm(-1j * dt * H)
    
    # Google Matrix Construction
    G = u / np.sum(u)
    G_matrix = np.tile(G, (N, 1)).T
    
    # Evolution Step
    coherent = (1 - omega) * (V @ rho @ V.conj().T)
    diag_rho = np.diag(rho).real
    classical = omega * np.diag(G_matrix.T @ diag_rho)
    return coherent + classical

# --- Step C: Execution & Benchmarking ---
# 1. Python Run
t0 = time.time()
rho_py = rho_0.copy()
for _ in range(iterations):
    rho_py = python_evolve(rho_py, u, Sigma, omega, delta_t)
t_py = time.time() - t0

# 2. Native C++ Run
t0 = time.time()
solver = gkls_solver.GKLSSolver(N, omega, delta_t)
# Construct Transposed Google Matrix for C++
G = u / np.sum(u)
solver.G_T = np.tile(G, (N, 1)) 
solver.compute_coherent_channel(Sigma, u)

rho_native = rho_0.copy()
for _ in range(iterations):
    rho_native = solver.evolve(rho_native)
t_native = time.time() - t0

# --- Step D: Error Analysis ---
error = np.linalg.norm(rho_py - rho_native, ord='fro')
speedup = t_py / t_native

print(f"--- Parity Test Results ---")
print(f"Frobenius Norm Error: {error:.2e}")
print(f"Python Time: {t_py:.4f}s")
print(f"Native Time: {t_native:.4f}s")
print(f"Speedup Factor: {speedup:.2f}x")