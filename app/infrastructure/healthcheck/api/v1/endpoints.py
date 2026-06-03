from fastapi import APIRouter, Request

health_router = APIRouter(prefix='/api/v1', tags=['health'])


@health_router.get('/health', summary='Health check')
async def health_check_endpoint(request: Request) -> dict[str, str]:
    return {'status': 'healthy'}
