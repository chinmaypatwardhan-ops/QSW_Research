#include <pybind11/pybind11.h>
#include <pybind11/eigen.h> // Crucial for automatic Eigen/NumPy conversion
#include "gkls_wrapper.cpp"

namespace py = pybind11;

PYBIND11_MODULE(gkls_solver, m) {
    py::class_<GKLSSolver>(m, "GKLSSolver")
        .def(py::init<int, double, double>())
        .def("compute_coherent_channel", &GKLSSolver::compute_coherent_channel)
        .def("evolve", &GKLSSolver::evolve)
        .def_readwrite("V", &GKLSSolver::V)
        .def_readwrite("G_T", &GKLSSolver::G_T);
}