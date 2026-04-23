#include "gkls_wrapper.cpp"
#include "p4_runtime_client.h"
#include <iostream>
#include <chrono>

int main() {
    // Phase 3: Stress Test Parameters
    int N_paths = 64; 
    int N_A_qubits = 2; 
    ChaoticGKLSSolver solver(N_paths, N_A_qubits, 0.2, 0.001, 0.1, 10.0, 0.5);
    P4RuntimeClient p4_client(CreateChannel("localhost:9559", InsecureChannelCredentials()), 1);

    int totalDim = solver.totalDim; // 192
    MatrixXcd rho = MatrixXcd::Identity(totalDim, totalDim) / static_cast<double>(totalDim);

    solver.compute_chaotic_hamiltonian();

    std::cout << "--- PROTOCOL 3: LIOUVILLIAN STRESS TEST (N=64, Dim=192) ---" << std::endl;

    for (int t = 0; t < 20; ++t) {
        auto start = std::chrono::high_resolution_clock::now();

        VectorXd u_paths = VectorXd::Constant(N_paths, 0.9);
        if (t >= 10) u_paths.segment(0, 10) = VectorXd::Constant(10, 0.01);

        // Stochastic Matrix Expansion
        VectorXd u_total = kroneckerProduct(VectorXd::Ones(solver.dimA), u_paths).eval();
        double u_sum = u_total.sum();
        solver.G_T_composite = MatrixXd::Zero(totalDim, totalDim);
        for(int i=0; i<totalDim; ++i) solver.G_T_composite.row(i) = u_total.transpose() / u_sum;

        // Evolution Loop
        for (int k = 0; k < 100; ++k) rho = solver.evolve(rho);

        // Telemetry extraction
        VectorXd weights = solver.extract_path_weights(rho);
        p4_client.update_group_weights(101, weights);

        auto end = std::chrono::high_resolution_clock::now();
        std::chrono::duration<double, std::milli> latency = end - start;

        std::cout << "[T=" << t << "] Latency: " << latency.count() << " ms | Lattice Sum: " << weights.head(10).sum() << std::endl;
    }
    return 0;
}