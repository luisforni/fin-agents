"""
Typed client for service-risk-engine.
"""
from uuid import UUID
from .base import BaseServiceClient


class RiskServiceClient(BaseServiceClient):
    """Facade over service-risk-engine HTTP API."""

    async def evaluate_risk(
        self,
        entity_id: UUID,
        entity_type: str,
        transactions: list[dict],
    ) -> dict:
        return await self._post("/scores", {
            "entity_id": str(entity_id),
            "entity_type": entity_type,
            "transactions": transactions,
        })

    async def get_latest_score(self, entity_id: UUID) -> dict | None:
        try:
            return await self._get(f"/scores/{entity_id}")
        except Exception:
            return None

    async def get_score_history(self, entity_id: UUID) -> list[dict]:
        return await self._get(f"/scores/{entity_id}/history")

    async def get_alerts(
        self,
        entity_id: UUID | None = None,
        severity: str | None = None,
        is_resolved: bool | None = None,
    ) -> list[dict]:
        params = {}
        if entity_id:
            params["entity_id"] = str(entity_id)
        if severity:
            params["severity"] = severity
        if is_resolved is not None:
            params["is_resolved"] = str(is_resolved).lower()
        return await self._get("/alerts", params=params)

    async def resolve_alert(self, alert_id: UUID) -> dict:
        return await self._patch(f"/alerts/{alert_id}/resolve")
