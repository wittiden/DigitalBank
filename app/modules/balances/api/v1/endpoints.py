from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Request

from app.api.v1.endpoints import CurrentAdmin, CurrentUser
from app.core.settings.limits.limiter import limiter
from app.infrastructure.unit_of_work.uow import UnitOfWork
from app.modules.balances.contracts.responses import FullBalanceInfoResponse, SecurityBalanceInfoResponse
from app.modules.balances.contracts.schemas import CloseBalanceSchema, CreateBalanceSchema
from app.modules.balances.service.use_cases import CreateBalanceService, DeleteBalanceService, ManageBalanceService, ShowBalanceService

user_balance_router = APIRouter(prefix='/api/v1/balances', tags=['balance'])
admin_balance_router = APIRouter(prefix='/api/v1/admin/balances', tags=['balance'])


@user_balance_router.post('/regular', response_model=SecurityBalanceInfoResponse, summary='Create regular balance')
@limiter.shared_limit('5/minute', scope='balance_creating')
@inject
async def create_regular_balance_endpoint(
    request: Request, current_user: CurrentUser, schema: CreateBalanceSchema, service: FromDishka[CreateBalanceService], uow: FromDishka[UnitOfWork]
) -> SecurityBalanceInfoResponse:
    dto = await service.create_regular_balance(current_user, schema.address, schema.pin, schema.currency, schema.amount)
    return SecurityBalanceInfoResponse.model_validate(dto)


@user_balance_router.post('/foreign', response_model=SecurityBalanceInfoResponse, summary='Create foreign balance')
@limiter.shared_limit('5/minute', scope='balance_creating')
@inject
async def create_foreign_balance_endpoint(
    request: Request, current_user: CurrentUser, schema: CreateBalanceSchema, service: FromDishka[CreateBalanceService], uow: FromDishka[UnitOfWork]
) -> SecurityBalanceInfoResponse:
    dto = await service.create_foreign_balance(current_user, schema.address, schema.pin, schema.currency, schema.amount)
    return SecurityBalanceInfoResponse.model_validate(dto)


@admin_balance_router.patch('/freeze/{balance_id}', summary='Freeze balance')
@limiter.limit('20/minute')
@inject
async def freeze_balance_endpoint(request: Request, current_user: CurrentAdmin, balance_id: UUID, service: FromDishka[ManageBalanceService], uow: FromDishka[UnitOfWork]) -> None:
    await service.freeze_balance(current_user, balance_id)


@admin_balance_router.patch('/unfreeze/{balance_id}', summary='Unfreeze balance')
@limiter.limit('20/minute')
@inject
async def unfreeze_balance_endpoint(request: Request, current_user: CurrentAdmin, balance_id: UUID, service: FromDishka[ManageBalanceService], uow: FromDishka[UnitOfWork]) -> None:
    await service.unfreeze_balance(current_user, balance_id)


@admin_balance_router.delete('/{balance_id}', summary='Delete balance by id')
@limiter.limit('10/minute')
@inject
async def delete_balance_by_id_endpoint(
    request: Request, current_user: CurrentAdmin, balance_id: UUID, service: FromDishka[DeleteBalanceService], uow: FromDishka[UnitOfWork]
) -> None:
    await service.delete_balance_by_id(current_user, balance_id)


@user_balance_router.delete('/me', summary='Close balance')
@limiter.limit('3/minute')
@inject
async def close_balance_endpoint(
    request: Request, current_user: CurrentUser, schema: CloseBalanceSchema, service: FromDishka[DeleteBalanceService], uow: FromDishka[UnitOfWork]
) -> None:
    await service.close_balance(current_user, schema.address, schema.pin, schema.currency)


@admin_balance_router.get('/', response_model=list[FullBalanceInfoResponse], summary='Get balances')
@inject
async def get_balances_endpoint(
    request: Request, current_user: CurrentAdmin, service: FromDishka[ShowBalanceService], uow: FromDishka[UnitOfWork], offset: int = 0, limit: int = 100
) -> list[FullBalanceInfoResponse]:
    dtos = await service.show_balances(current_user, offset, limit)
    return [FullBalanceInfoResponse.model_validate(dto) for dto in dtos]


@admin_balance_router.get('/by_id', response_model=FullBalanceInfoResponse, summary='Get balance by id')
@inject
async def get_balance_by_id_endpoint(
    request: Request, current_user: CurrentAdmin, balance_id: UUID, service: FromDishka[ShowBalanceService], uow: FromDishka[UnitOfWork]
) -> FullBalanceInfoResponse:
    dto = await service.show_balance_by_id(current_user, balance_id)
    return FullBalanceInfoResponse.model_validate(dto)


@admin_balance_router.get('/by_wallet_id', response_model=list[FullBalanceInfoResponse], summary='Get balances by wallet id')
@inject
async def get_balances_by_wallet_id_endpoint(
    request: Request, current_user: CurrentAdmin, wallet_id: UUID, service: FromDishka[ShowBalanceService], uow: FromDishka[UnitOfWork]
) -> list[FullBalanceInfoResponse]:
    dtos = await service.show_balances_by_wallet_id(current_user, wallet_id)
    return [FullBalanceInfoResponse.model_validate(dto) for dto in dtos]
