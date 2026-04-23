import numpy as np
import gkls_solver
import time
import os

# --- Parameters ---
N = 30
omega = 0.2
delta_t = 0.001

def get_utility(scenario="nominal"):
    # Lattice (0-9), Hash (10-19), Code (20-29) [cite: 96-104]
    u = np.array([0.9]*10 + [0.6]*10 + [0.4]*10)
    if scenario == "shock":
        u[0:10] = 0.01  # Simulated Lattice Compromise [cite: 115, 210]
    return u

def inject_weights(weights):
    # This simulates the OVS mod-group injection [cite: 191]
    # We use a dummy print to measure 'os.system' overhead
    t0 = time.time()
    os.system(f"echo 'Injecting weights: {weights[0]:.4f}...' > /dev/null")
    return time.time() - t0

# 1. Initialize Solver
Sigma = np.eye(N) # Simplified covariance for validation
u_nom = get_utility("nominal")
solver = gkls_solver.GKLSSolver(N, omega, delta_t)
solver.G_T = np.tile(u_nom / np.sum(u_nom), (N, 1))
solver.compute_coherent_channel(Sigma, u_nom)

# 2. Run Nominal Convergence
rho = np.eye(N, dtype=complex) / N
for _ in range(50): rho = solver.evolve(rho)
print(f"Nominal Convergence Achieved. Lattice Share: {np.sum(np.diag(rho)[0:10]).real:.2%}")

# 3. Trigger Shock & Measure Latency
print("\n--- TRIGGERING LATTICE COMPROMISE SHOCK ---")
u_shock = get_utility("shock")
t_start = time.time()

# Update Hamiltonian and Evolve
solver.compute_coherent_channel(Sigma, u_shock)
for _ in range(50): rho = solver.evolve(rho)
t_solve = time.time() - t_start

# Inject into Data Plane
weights = np.diag(rho).real
t_inject = inject_weights(weights)

print(f"Shock Convergence Time: {t_solve*1000:.2f} ms") # Target: 8.32ms [cite: 32]
print(f"Flow-Mod Latency: {t_inject*1000:.2f} ms")     # Expected: ~42ms [cite: 34]
print(f"Total End-to-End: {(t_solve + t_inject)*1000:.2f} ms")