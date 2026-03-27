"""
Typed client for service-transactions.
"""
from uuid import UUID
from .base import BaseServiceClient


class TransactionsServiceClient(BaseServiceClient):
    """Facade over service-transactions HTTP API."""

    async def get_accounts(self, user_id: UUID) -> list[dict]:
        return await self._get("/accounts", params={"user_id": str(user_id)})

    async def get_account(self, account_id: UUID) -> dict:
        return await self._get(f"/accounts/{account_id}")

    async def create_account(self, user_id: UUID, account_type: str, currency: str = "EUR") -> dict:
        return await self._post("/accounts", {
            "user_id": str(user_id),
            "account_type": account_type,
            "currency": currency,
        })

    async def list_transactions(
        self,
        account_id: UUID | None = None,
        page: int = 1,
        size: int = 50,
        **filters,
    ) -> dict:
        params = {"page": page, "size": size}
        if account_id:
            params["account_id"] = str(account_id)
        params.update({k: str(v) for k, v in filters.items() if v is not None})
        return await self._get("/transactions", params=params)

    async def get_transaction(self, transaction_id: UUID) -> dict:
        return await self._get(f"/transactions/{transaction_id}")

    async def create_transaction(self, payload: dict) -> dict:
        return await self._post("/transactions", payload)

    async def get_monthly_summary(self, account_id: UUID, year: int, month: int) -> dict:
        return await self._get(
            "/transactions/summary/monthly",
            params={"account_id": str(account_id), "year": year, "month": month},
        )
