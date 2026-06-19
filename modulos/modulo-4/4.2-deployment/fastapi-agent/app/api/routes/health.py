from fastapi import APIRouter, Request

from app.schemas.health import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health(request: Request) -> HealthResponse:
    """Endpoint mínimo para verificar se a API está no ar."""

    settings = request.app.state.settings
    return HealthResponse(status="ok", service=settings.app_name)

