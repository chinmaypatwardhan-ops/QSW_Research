from bcc import BPF

# eBPF Program
program = """
TRACEPOINT_PROBE(syscalls, sys_enter_read) {
    char comm[16];
    bpf_get_current_comm(&comm, sizeof(comm));
    
    // Check if the file descriptor matches our device (simplified logic)
    // In a full implementation, we track the specific FD per process
    bpf_trace_printk("Process %s is requesting entropy\\n", comm);
    return 0;
}
"""

# Load and run
bpf = BPF(text=program)
print("QBOM Monitor Active... Press Ctrl+C to stop.")
bpf.trace_print()