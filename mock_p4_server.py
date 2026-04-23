import grpc
from concurrent import futures
import sys
import os

# Align search paths for generated protos
sys.path.append(os.path.join(os.getcwd(), 'p4runtime/proto'))

import p4.v1.p4runtime_pb2 as p4rt
import p4.v1.p4runtime_pb2_grpc as p4rt_grpc

class MockP4RuntimeServicer(p4rt_grpc.P4RuntimeServicer):
    def Write(self, request, context):
        print(f"--- WriteRequest Received (Device ID: {request.device_id}) ---")
        for update in request.updates:
            if update.entity.HasField("action_profile_group"):
                group = update.entity.action_profile_group
                print(f"Group ID: {group.group_id}")
                for member in group.members:
                    # Weight verification: normalized to (Weight / 1000)
                    weight = member.weight / 1000.0
                    print(f"  -> Path {member.member_id}: Weight {weight:.4f}")
        return p4rt.WriteResponse()

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    p4rt_grpc.add_P4RuntimeServicer_to_server(MockP4RuntimeServicer(), server)
    server.add_insecure_port('[::]:9559')
    print("Mock P4Runtime Server active on port 9559.")
    server.start()
    server.wait_for_termination()

if __name__ == '__main__':
    serve()