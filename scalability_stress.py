import numpy as np
import gkls_solver
import time
from scipy.linalg import expm

N = 128  # Target density for datacenter fabrics
omega = 0.2
delta_t = 0.001

# Initialize matrices
Sigma = np.random.rand(N, N)
Sigma = (Sigma + Sigma.T) / 2
np.fill_diagonal(Sigma, 0)
u = np.random.rand(N)
rho_0 = np.zeros((N, N), dtype=complex)
rho_0[0, 0] = 1.0 + 0j

# Benchmarking
def benchmark_solver(name, iterations=10):
    rho = rho_0.copy()
    if name == "python":
        t0 = time.time()
        for _ in range(iterations):
            H = -Sigma + np.diag(u)
            V = expm(-1j * delta_t * H)
            G = u / np.sum(u)
            coherent = (1 - omega) * (V @ rho @ V.conj().T)
            rho = coherent + omega * np.diag(np.tile(G, (N, 1)).T.T @ np.diag(rho).real)
        return time.time() - t0
    else:
        solver = gkls_solver.GKLSSolver(N, omega, delta_t)
        solver.G_T = np.tile(u / np.sum(u), (N, 1))
        solver.compute_coherent_channel(Sigma, u)
        t0 = time.time()
        for _ in range(iterations):
            rho = solver.evolve(rho)
        return time.time() - t0

t_py = benchmark_solver("python")
t_native = benchmark_solver("native")

print(f"--- Scalability Stress Test (N={N}) ---")
print(f"Python Average Iteration: {t_py/10:.4f}s")
print(f"Native Average Iteration: {t_native/10:.4f}s")
print(f"Scaling Speedup: {t_py/t_native:.2f}x")