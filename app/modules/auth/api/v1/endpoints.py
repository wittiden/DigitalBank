from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Request

from app.api.v1.endpoints import CurrentUser
from app.core.settings.limits.limiter import limiter
from app.infrastructure.unit_of_work.uow import UnitOfWork
from app.modules.auth.contracts.responses import TokenInfoResponse
from app.modules.auth.contracts.schema import LoginUserSchema, RefreshTokensSchema
from app.modules.auth.service.use_cases import AuthService

auth_router = APIRouter(prefix='/api/v1/auth', tags=['auth'])


@auth_router.post('/login', response_model=TokenInfoResponse, summary='Login user')
@limiter.limit('5/minute')
@inject
async def login_user_endpoint(request: Request, schema: LoginUserSchema, service: FromDishka[AuthService], uow: FromDishka[UnitOfWork]) -> TokenInfoResponse:
    dto = await service.login_user(schema.email, schema.password)
    return TokenInfoResponse.model_validate(dto)


@auth_router.post('/logout', summary='Logout user')
@limiter.limit('10/minute')
@inject
async def logout_user_endpoint(request: Request, current_user: CurrentUser, service: FromDishka[AuthService], uow: FromDishka[UnitOfWork]) -> None:
    await service.logout_user(current_user)


@auth_router.post('/refresh', response_model=TokenInfoResponse, summary='Refresh tokens')
@limiter.limit('30/minute')
@inject
async def refresh_tokens_endpoint(request: Request, schema: RefreshTokensSchema, service: FromDishka[AuthService], uow: FromDishka[UnitOfWork]) -> TokenInfoResponse:
    dto = await service.refresh_tokens(schema.refresh_token)
    return TokenInfoResponse.model_validate(dto)
