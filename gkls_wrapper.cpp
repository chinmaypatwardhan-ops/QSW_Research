#ifndef GKLS_WRAPPER_CPP
#define GKLS_WRAPPER_CPP

#include <Eigen/Dense>
#include <unsupported/Eigen/MatrixFunctions>
#include <unsupported/Eigen/KroneckerProduct>
#include <complex>
#include <omp.h> // Include OpenMP

using namespace Eigen;

class ChaoticGKLSSolver {
public:
    int dimA, dimB, totalDim;
    double omega, delta_t, alpha, kappa, g_coupling;
    MatrixXcd V;
    MatrixXd G_T_composite;

    ChaoticGKLSSolver(int n_paths, int n_A_qubits, double w, double dt, double a, double k, double g) 
        : dimB(n_paths), omega(w), delta_t(dt), alpha(a), kappa(k), g_coupling(g) {
        dimA = n_A_qubits + 1;
        totalDim = dimA * dimB;
    }

    MatrixXcd construct_Jz(int dim) {
        MatrixXcd Jz = MatrixXcd::Zero(dim, dim);
        double j = (dim - 1) / 2.0;
        for (int i = 0; i < dim; ++i) Jz(i, i) = j - i;
        return Jz;
    }

    void compute_chaotic_hamiltonian() {
        MatrixXcd Jz_A = construct_Jz(dimA);
        MatrixXcd I_A = MatrixXcd::Identity(dimA, dimA);
        MatrixXcd I_B = MatrixXcd::Identity(dimB, dimB);
        
        double j = (dimA - 1) / 2.0;
        MatrixXcd H_KT = (alpha / (2.0 * j)) * (Jz_A * Jz_A) + kappa * Jz_A;
        
        MatrixXcd p_B = MatrixXcd::Zero(dimB, dimB);
        #pragma omp parallel for collapse(2) // Parallelize matrix initialization
        for(int i=0; i<dimB-1; ++i) {
            for(int j=0; j<dimB; j++) {
                if(j == i+1) p_B(i, j) = std::complex<double>(0, -1);
                if(j == i-1) p_B(i, j) = std::complex<double>(0, 1);
            }
        }

        MatrixXcd H_comp = kroneckerProduct(H_KT, I_B).eval() + 
                          g_coupling * kroneckerProduct(Jz_A, p_B).eval();

        this->V = (-std::complex<double>(0, 1) * (1.0 - omega) * delta_t * H_comp).exp();
    }

    VectorXd extract_path_weights(const MatrixXcd& rho_total) {
        VectorXd weights = VectorXd::Zero(dimB);
        // Partial trace can be parallelized for larger N
        for (int j = 0; j < dimB; ++j) {
            for (int i = 0; i < dimA; ++i) {
                int idx = i * dimB + j;
                weights(j) += rho_total(idx, idx).real();
            }
        }
        return weights;
    }

    MatrixXcd evolve(const MatrixXcd& rho) {
        // Coherent step: V * rho * V^adj
        MatrixXcd rho_coherent = V * rho * V.adjoint();
        VectorXd p = rho.diagonal().real();
        VectorXd p_stochastic = G_T_composite.transpose() * p;
        
        MatrixXcd rho_next = (1.0 - omega) * rho_coherent;
        
        // Parallelize the stochastic update loop
        #pragma omp parallel for
        for (int i = 0; i < totalDim; ++i) {
            rho_next(i, i) += omega * p_stochastic(i);
        }
        return rho_next;
    }
};
#endif