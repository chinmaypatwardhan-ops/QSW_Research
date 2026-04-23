#include <core.p4>
#include <v1model.p4>

struct metadata_t {
    bit<32> group_id;
}
struct headers_t {
    ethernet_t ethernet;
    ipv4_t     ipv4;
}

// Action Selector for GKLS-weighted multipath routing
action_selector(
    name = "as_qsw_routing",
    size = 1024,
    implementation = "weighted",
    hash = "crc16"
) action_profile_as_qsw;

table t_qsw_multipath {
    key = {
        hdr.ipv4.dstAddr : lpm;
    }
    actions = {
        @implementation(action_profile_as_qsw)
        forward_qsw;
        drop;
    }
    size = 1024;
}

// Logic to assign group IDs based on destination prefixes...