"""FastAPI server for SQL Linter."""

from typing import Optional, List
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, generate_latest
from fastapi.responses import Response
import time

from sql_linter import SQLLinter, __version__
from sql_linter.core.models import LintResult, SchemaInfo
from sql_linter.core.config import Config

# Metrics
request_count = Counter("sql_linter_requests_total", "Total requests", ["endpoint", "status"])
request_duration = Histogram("sql_linter_request_duration_seconds", "Request duration")
lint_duration = Histogram("sql_linter_lint_duration_seconds", "Lint duration")

# Initialize app
app = FastAPI(
    title="SQL Linter API",
    description="AI-powered SQL linting and optimization",
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global linter instance
config = Config()
linter = SQLLinter(config)


# Request/Response Models
class LintRequest(BaseModel):
    """Request model for linting."""

    query: str = Field(..., description="SQL query to lint", min_length=1)
    dialect: Optional[str] = Field(None, description="SQL dialect (postgres, mysql, etc.)")
    enable_ai: bool = Field(True, description="Enable AI suggestions")
    schema: Optional[SchemaInfo] = Field(None, description="Database schema for context")


class LintResponse(BaseModel):
    """Response model for linting."""

    result: LintResult
    success: bool


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    version: str
    ai_enabled: bool


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str
    detail: Optional[str] = None


# Middleware
@app.middleware("http")
async def add_metrics(request: Request, call_next):
    """Add request metrics."""
    start_time = time.time()

    response = await call_next(request)

    duration = time.time() - start_time
    request_duration.observe(duration)
    request_count.labels(endpoint=request.url.path, status=response.status_code).inc()

    return response


# Routes
@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check."""
    return HealthResponse(
        status="healthy", version=__version__, ai_enabled=config.ai.enabled
    )


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy", version=__version__, ai_enabled=config.ai.enabled
    )


@app.post("/lint", response_model=LintResponse)
async def lint_query(request: LintRequest):
    """
    Lint a SQL query.

    Args:
        request: Lint request with query and options

    Returns:
        Lint results with issues and suggestions
    """
    try:
        # Update dialect if specified
        if request.dialect:
            linter.set_dialect(request.dialect)

        # Lint the query
        start_time = time.time()
        result = linter.lint(
            sql=request.query, schema=request.schema, enable_ai=request.enable_ai
        )
        lint_duration.observe(time.time() - start_time)

        return LintResponse(result=result, success=True)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Linting error: {str(e)}")


@app.post("/lint/batch", response_model=List[LintResponse])
async def lint_batch(requests: List[LintRequest]):
    """
    Lint multiple SQL queries.

    Args:
        requests: List of lint requests

    Returns:
        List of lint results
    """
    if len(requests) > 100:
        raise HTTPException(status_code=400, detail="Maximum 100 queries per batch")

    results = []
    for req in requests:
        try:
            if req.dialect:
                linter.set_dialect(req.dialect)

            result = linter.lint(sql=req.query, schema=req.schema, enable_ai=req.enable_ai)
            results.append(LintResponse(result=result, success=True))
        except Exception as e:
            # Continue with other queries on error
            error_result = LintResult(
                query=req.query,
                issues=[],
                passed=False,
                dialect="generic",
                execution_time_ms=0,
                ai_enhanced=False,
                metadata={"error": str(e)},
            )
            results.append(LintResponse(result=error_result, success=False))

    return results


@app.get("/rules")
async def list_rules():
    """List all available linting rules."""
    from sql_linter.rules import registry

    rules = []
    for rule in registry.get_all():
        rules.append(
            {
                "rule_id": rule.rule_id,
                "name": rule.name,
                "description": rule.description,
                "severity": rule.severity.value,
                "enabled": rule.enabled,
            }
        )
    return {"rules": rules}


@app.get("/dialects")
async def list_dialects():
    """List supported SQL dialects."""
    from sql_linter.parsers.sql_parser import SQLParser

    return {"dialects": ["generic"] + SQLParser.SUPPORTED_DIALECTS}


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return Response(content=generate_latest(), media_type="text/plain")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(error=exc.detail, detail=str(exc)).model_dump(),
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(error="Internal server error", detail=str(exc)).model_dump(),
    )


def main():
    """Start the server."""
    import uvicorn

    uvicorn.run(
        "sql_linter.api.server:app",
        host=config.api.host,
        port=config.api.port,
        reload=config.api.reload,
        workers=config.api.workers,
        log_level=config.api.log_level,
    )


if __name__ == "__main__":
    main()
