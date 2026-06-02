from typing import Annotated

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.infrastructure.database.models import UserModel
from app.modules.auth.service.use_cases import ShowCurrentUserService

health_router = APIRouter(prefix='/api/v1', tags=['health'])

security = HTTPBearer()


def get_access_token(creds: HTTPAuthorizationCredentials = Depends(security)) -> str:
    return creds.credentials


@inject
async def current_user(service: FromDishka[ShowCurrentUserService], token: str = Depends(get_access_token)) -> 'UserModel':
    return await service.show_current_user(token)


@inject
async def current_admin(service: FromDishka[ShowCurrentUserService], token: str = Depends(get_access_token)) -> 'UserModel':
    return await service.show_current_admin(token)


CurrentUser = Annotated[UserModel, Depends(current_user)]
CurrentAdmin = Annotated[UserModel, Depends(current_admin)]


@health_router.get('/health', summary='Health check')
async def health_check_endpoint(request: Request) -> dict[str, str]:
    return {'status': 'healthy'}
