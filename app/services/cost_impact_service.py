from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import CostDriverType
from app.repositories.cost_driver_repository import CostDriverRepository
from app.repositories.shipment_repository import ShipmentRepository
from app.schemas.cost_driver import CostImpactRequest, CostImpactResponse


class CostImpactService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.shipment_repo = ShipmentRepository(session)
        self.driver_repo = CostDriverRepository(session)

    async def simulate(self, request: CostImpactRequest) -> CostImpactResponse:
        shipment = await self.shipment_repo.get_by_id(request.shipment_id)
        if shipment is None:
            raise ValueError("Shipment not found")

        fx = await self.driver_repo.latest_by_type(CostDriverType.fx)
        energy = await self.driver_repo.latest_by_type(CostDriverType.energy)
        insurance = await self.driver_repo.latest_by_type(CostDriverType.insurance)
        tariff = await self.driver_repo.latest_by_type(CostDriverType.tariff)

        fx_value = fx.value if fx else 1.0
        energy_value = energy.value if energy else 0.0
        insurance_value = insurance.value if insurance else 0.0
        tariff_value = tariff.value if tariff else 0.0

        baseline_cost = shipment.declared_value * fx_value * (1 + energy_value + insurance_value + tariff_value)

        shocked_fx = fx_value * (1 + request.fx_shock_pct / 100)
        shocked_energy = energy_value * (1 + request.energy_shock_pct / 100)
        shocked_insurance = insurance_value * (1 + request.insurance_shock_pct / 100)

        shocked_cost = shipment.declared_value * shocked_fx * (1 + shocked_energy + shocked_insurance + tariff_value)
        delta_cost = shocked_cost - baseline_cost

        breakdown = {
            "baseline": {
                "declared_value": shipment.declared_value,
                "fx": fx_value,
                "energy": energy_value,
                "insurance": insurance_value,
                "tariff": tariff_value,
            },
            "shocked": {
                "fx": shocked_fx,
                "energy": shocked_energy,
                "insurance": shocked_insurance,
            },
        }

        return CostImpactResponse(
            shipment_id=shipment.id,
            baseline_cost=baseline_cost,
            shocked_cost=shocked_cost,
            delta_cost=delta_cost,
            breakdown=breakdown,
        )
