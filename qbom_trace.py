from bcc import BPF
import time

# Optimized eBPF Program with Kernel-Side Filtering
ebpf_code = """
#include <uapi/linux/ptrace.h>
#include <linux/fs.h>

BPF_HASH(last_alert, u32, u64); // PID -> Last Alert Timestamp (ns)

int kprobe__vfs_read(struct pt_regs *ctx, struct file *file) {
    u32 pid = bpf_get_current_pid_tgid() >> 32;
    u64 now = bpf_ktime_get_ns();
    
    // Path resolution
    struct qstr d_name = file->f_path.dentry->d_name;
    char filename[32];
    bpf_probe_read_kernel(&filename, sizeof(filename), d_name.name);

    if (filename[0] == 'q' && filename[1] == 'q' && filename[2] == 'r') {
        u64 *last_ts = last_alert.lookup(&pid);
        
        // Rate Limit: Only alert if > 1,000,000 ns (1ms) since last alert
        if (!last_ts || (now - *last_ts) > 1000000) {
            bpf_trace_printk("QBOM_ALERT: PID %d (Rate Limited)\\n", pid);
            last_alert.update(&pid, &now);
        }
    }
    return 0;
}
"""

b = BPF(text=ebpf_code)
print("--- Optimized QBOM Monitor (Kernel Filtering) ---")
b.trace_print()

# Dictionary to track PID and timestamp of last access
last_access = {}
THRESHOLD_NS = 1000000 # 1ms threshold

def print_event(cpu, data, size):
    # Only print if this PID is requesting entropy too frequently
    # This reduces 'Huge Output' while maintaining high-assurance security
    curr_time = time.time_ns()
    pid = bpf_get_current_pid_tgid() >> 32
    
    if pid in last_access:
        if (curr_time - last_access[pid]) < THRESHOLD_NS:
            print(f"CRITICAL: PID {pid} is flooding the QRNG. Potential Side-Channel.")
            
    last_access[pid] = curr_time
# Load BPF program
b = BPF(text=ebpf_code)
print("--- QBOM (Quantum Bill of Materials) Monitor Started ---")
print("Tracking accesses to /dev/qqrng_mock...")
import gkls_solver
import numpy as np

# Test initialization
solver = gkls_solver.GKLSSolver(30, 0.2, 0.001)
print("Native GKLS Solver Loaded Successfully.")
# Loop and print output
try:
    b.trace_print()
except KeyboardInterrupt:
    exit()