#ifndef P4_RUNTIME_CLIENT_H
#define P4_RUNTIME_CLIENT_H

#include <grpcpp/grpcpp.h>
#include "p4runtime/proto/p4/v1/p4runtime.grpc.pb.h"
#include <Eigen/Dense>
#include <cmath>

using namespace p4::v1;
using namespace grpc;

class P4RuntimeClient {
public:
    P4RuntimeClient(std::shared_ptr<Channel> channel, uint64_t device_id)
        : stub_(P4Runtime::NewStub(channel)), device_id_(device_id) {}

    bool update_group_weights(uint32_t group_id, const Eigen::VectorXd& weights) {
        WriteRequest request;
        request.set_device_id(device_id_);
        auto* update = request.add_updates();
        update->set_type(Update_Type_MODIFY);
        auto* entity = update->mutable_entity();
        auto* group = entity->mutable_action_profile_group();
        
        group->set_group_id(group_id);

        for (int i = 0; i < weights.size(); ++i) {
            auto* member = group->add_members();
            member->set_member_id(i + 1);
            // Precision Fix: Rounding to 10^4 scale
            member->set_weight(static_cast<int32_t>(std::round(weights(i) * 10000)));
        }

        ClientContext context;
        WriteResponse response;
        return stub_->Write(&context, request, &response).ok();
    }

private:
    std::unique_ptr<P4Runtime::Stub> stub_;
    uint64_t device_id_;
};

#endif