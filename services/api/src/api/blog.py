from loguru import logger
from typing import List

import grpc

from api.models import CreatePostRequest, PostResponse, GrpcHealthResponse
from contracts.generated.blog_pb2 import GetPostRequest, ListPostsRequest, Post, CreatePostRequest as GrpcCreatePostRequest
from contracts.generated.blog_pb2_grpc import BlogServiceStub
from grpc_health.v1 import health_pb2, health_pb2_grpc


class BlogClient:
    def __init__(self, host: str = "127.0.0.1", port: int = 50051):
        self._target = f"{host}:{port}"
        self._channel = grpc.insecure_channel(self._target)
        self.client = BlogServiceStub(self._channel)

        # add gRPC Health Checking stub on the same channel
        self._health = health_pb2_grpc.HealthStub(self._channel)

    def create_post(self, request: CreatePostRequest) -> PostResponse:
        grpc_request = GrpcCreatePostRequest(
            title=request.title,
            content=request.content,
            author=request.author
        )
        logger.info(f"Creating post: {grpc_request}")
        response = self.client.CreatePost(grpc_request)
        return self._post_to_response(response)

    def get_post(self, post_id: str) -> PostResponse:
        response = self.client.GetPost(GetPostRequest(id=post_id))
        return self._post_to_response(response)

    def list_posts(self, page: int = 1, page_size: int = 10) -> tuple[List[PostResponse], int]:
        response = self.client.ListPosts(
            ListPostsRequest(page=page, page_size=page_size)
        )
        posts = [self._post_to_response(post) for post in response.posts]
        return posts, response.total

    def grpc_health(self, service: str = "blog.BlogService") -> GrpcHealthResponse:
        try:
            # Ask the gRPC Health service for the current status of service.
            health = self._health.Check(health_pb2.HealthCheckRequest(service=service))

            if health.status == health_pb2.HealthCheckResponse.SERVING:
                return GrpcHealthResponse(
                    grpc_up=True,
                    service=service,
                    status="SERVING",
                    details=f"Listening on {self._target}"
                )

            return GrpcHealthResponse(
                grpc_up=False,
                service=service,
                status="NOT_SERVING",
                details=f"Health status is NOT_SERVING on {self._target}"
            )

        except grpc.RpcError as e:
            # Transport-level failure handling
            return GrpcHealthResponse(
                grpc_up=False,
                service=service,
                status="UNAVAILABLE",
                details=f"{e.code().name if hasattr(e, 'code') else 'UNAVAILABLE'}: {e.details() if hasattr(e, 'details') else str(e)}"
            )
        except Exception as e:
            # Unexpected local error handling
            return GrpcHealthResponse(
                grpc_up=False,
                service=service,
                status="UNAVAILABLE",
                details=str(e)
            )

    def _post_to_response(self, post: Post) -> PostResponse:
        return PostResponse(
            id=post.id,
            title=post.title,
            content=post.content,
            author=post.author,
            created_at=post.created_at
        )