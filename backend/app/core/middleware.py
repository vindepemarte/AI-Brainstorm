from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import logging
import time
import asyncio
from typing import Callable
import traceback
from sqlalchemy.exc import SQLAlchemyError
from pydantic import ValidationError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """Comprehensive error handling middleware with retry logic."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        try:
            response = await call_next(request)
            process_time = time.time() - start_time
            response.headers["X-Process-Time"] = str(process_time)
            return response
            
        except Exception as exc:
            process_time = time.time() - start_time
            return await self.handle_exception(request, exc, process_time)
    
    async def handle_exception(self, request: Request, exc: Exception, process_time: float) -> JSONResponse:
        """Handle different types of exceptions with appropriate responses."""
        
        # Log the exception
        logger.error(
            f"Exception in {request.method} {request.url}: {str(exc)}",
            extra={
                "method": request.method,
                "url": str(request.url),
                "process_time": process_time,
                "exception_type": type(exc).__name__,
                "traceback": traceback.format_exc()
            }
        )
        
        # Database errors
        if isinstance(exc, SQLAlchemyError):
            return JSONResponse(
                status_code=500,
                content={
                    "detail": "Database operation failed",
                    "error_type": "database_error",
                    "timestamp": time.time()
                },
                headers={"X-Process-Time": str(process_time)}
            )
        
        # Validation errors
        if isinstance(exc, (ValidationError, RequestValidationError)):
            return JSONResponse(
                status_code=422,
                content={
                    "detail": "Validation error",
                    "error_type": "validation_error",
                    "errors": getattr(exc, 'errors', lambda: [])() if hasattr(exc, 'errors') else [str(exc)],
                    "timestamp": time.time()
                },
                headers={"X-Process-Time": str(process_time)}
            )
        
        # HTTP exceptions
        if isinstance(exc, (HTTPException, StarletteHTTPException)):
            return JSONResponse(
                status_code=exc.status_code,
                content={
                    "detail": exc.detail,
                    "error_type": "http_error",
                    "timestamp": time.time()
                },
                headers={"X-Process-Time": str(process_time)}
            )
        
        # LLM/API related errors
        if "openrouter" in str(exc).lower() or "api" in str(exc).lower():
            return JSONResponse(
                status_code=503,
                content={
                    "detail": "External API service temporarily unavailable",
                    "error_type": "api_error",
                    "timestamp": time.time(),
                    "retry_after": 30
                },
                headers={
                    "X-Process-Time": str(process_time),
                    "Retry-After": "30"
                }
            )
        
        # Generic server errors
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Internal server error",
                "error_type": "server_error",
                "timestamp": time.time()
            },
            headers={"X-Process-Time": str(process_time)}
        )


class RetryMiddleware(BaseHTTPMiddleware):
    """Middleware for handling retries on failed requests."""
    
    def __init__(self, app, max_retries: int = 3, retry_delay: float = 1.0):
        super().__init__(app)
        self.max_retries = max_retries
        self.retry_delay = retry_delay
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Only retry for specific endpoints that are safe to retry
        retry_safe_paths = [
            "/api/v1/teams",
            "/api/v1/conversations",
            "/api/v1/messages"
        ]
        
        should_retry = (
            request.method in ["GET", "POST"] and
            any(path in str(request.url) for path in retry_safe_paths)
        )
        
        if not should_retry:
            return await call_next(request)
        
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                response = await call_next(request)
                
                # Retry on 5xx status codes
                if response.status_code >= 500 and attempt < self.max_retries:
                    logger.warning(
                        f"Retrying request {request.method} {request.url} "
                        f"(attempt {attempt + 1}/{self.max_retries + 1}) "
                        f"due to status code {response.status_code}"
                    )
                    await asyncio.sleep(self.retry_delay * (2 ** attempt))  # Exponential backoff
                    continue
                
                return response
                
            except Exception as exc:
                last_exception = exc
                
                if attempt < self.max_retries:
                    logger.warning(
                        f"Retrying request {request.method} {request.url} "
                        f"(attempt {attempt + 1}/{self.max_retries + 1}) "
                        f"due to exception: {str(exc)}"
                    )
                    await asyncio.sleep(self.retry_delay * (2 ** attempt))  # Exponential backoff
                    continue
                
                # Re-raise the last exception if all retries failed
                raise last_exception
        
        # This should never be reached, but just in case
        if last_exception:
            raise last_exception
        
        return await call_next(request)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging all requests and responses."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        # Log request
        logger.info(
            f"Request: {request.method} {request.url}",
            extra={
                "method": request.method,
                "url": str(request.url),
                "client_ip": request.client.host if request.client else None,
                "user_agent": request.headers.get("user-agent"),
                "timestamp": start_time
            }
        )
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        
        # Log response
        logger.info(
            f"Response: {response.status_code} for {request.method} {request.url}",
            extra={
                "method": request.method,
                "url": str(request.url),
                "status_code": response.status_code,
                "process_time": process_time,
                "timestamp": time.time()
            }
        )
        
        response.headers["X-Process-Time"] = str(process_time)
        return response


class RateLimitingMiddleware(BaseHTTPMiddleware):
    """Simple rate limiting middleware."""
    
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests = {}  # client_ip -> list of timestamps
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        client_ip = request.client.host if request.client else "unknown"
        current_time = time.time()
        
        # Clean old requests (older than 1 minute)
        if client_ip in self.requests:
            self.requests[client_ip] = [
                req_time for req_time in self.requests[client_ip]
                if current_time - req_time < 60
            ]
        else:
            self.requests[client_ip] = []
        
        # Check rate limit
        if len(self.requests[client_ip]) >= self.requests_per_minute:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Rate limit exceeded",
                    "error_type": "rate_limit_error",
                    "retry_after": 60,
                    "timestamp": current_time
                },
                headers={"Retry-After": "60"}
            )
        
        # Add current request
        self.requests[client_ip].append(current_time)
        
        return await call_next(request)


# Exception handlers for global error handling
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors globally."""
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Validation error",
            "error_type": "validation_error",
            "errors": exc.errors(),
            "timestamp": time.time()
        }
    )


async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions globally."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "error_type": "http_error",
            "timestamp": time.time()
        }
    )


async def general_exception_handler(request: Request, exc: Exception):
    """Handle all other exceptions globally."""
    logger.error(
        f"Unhandled exception: {str(exc)}",
        extra={
            "method": request.method,
            "url": str(request.url),
            "exception_type": type(exc).__name__,
            "traceback": traceback.format_exc()
        }
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error_type": "server_error",
            "timestamp": time.time()
        }
    )