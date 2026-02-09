from loguru import logger
from concurrent import futures

import grpc

from blog.service import BlogService
from contracts.generated import blog_pb2_grpc

from grpc_health.v1 import health, health_pb2, health_pb2_grpc


def serve():
    logger.info("Starting gRPC server")
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    blog_pb2_grpc.add_BlogServiceServicer_to_server(BlogService(), server)

    # Register gRPC health service
    health_servicer = health.HealthServicer()
    health_pb2_grpc.add_HealthServicer_to_server(health_servicer, server)
    # Mark service as healthy
    health_servicer.set("blog.BlogService", health_pb2.HealthCheckResponse.SERVING)

    server.add_insecure_port("[::]:50051")
    server.start()
    server.wait_for_termination()

if __name__ == '__main__':
    serve()