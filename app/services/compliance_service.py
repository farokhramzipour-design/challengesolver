from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.regulation import Regulation
from app.repositories.compliance_repository import ComplianceTemplateRepository
from app.repositories.regulation_repository import RegulationRepository
from app.repositories.shipment_repository import ShipmentRepository
from app.schemas.compliance import ComplianceChecklist, ComplianceGenerateRequest, ComplianceTask

EU_COUNTRIES = {
    "AT",
    "BE",
    "BG",
    "HR",
    "CY",
    "CZ",
    "DK",
    "EE",
    "FI",
    "FR",
    "DE",
    "GR",
    "HU",
    "IE",
    "IT",
    "LV",
    "LT",
    "LU",
    "MT",
    "NL",
    "PL",
    "PT",
    "RO",
    "SK",
    "SI",
    "ES",
    "SE",
}


class ComplianceService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.reg_repo = RegulationRepository(session)
        self.template_repo = ComplianceTemplateRepository(session)
        self.shipment_repo = ShipmentRepository(session)

    async def generate_checklist(self, request: ComplianceGenerateRequest) -> ComplianceChecklist:
        shipment = None
        if request.shipment_id:
            shipment = await self.shipment_repo.get_by_id(request.shipment_id)

        destination = request.destination_country or (shipment.destination_country if shipment else None)
        region = "EU" if destination and destination.upper() in EU_COUNTRIES else "UK"

        regulation: Regulation | None = None
        if request.regulation_code:
            regulation = await self.reg_repo.get_by_code(request.regulation_code)
        if regulation is None:
            result = await self.session.execute(select(Regulation).where(Regulation.region == region))
            regulation = result.scalars().first()
        if regulation is None:
            raise ValueError("No regulation found for the given inputs")

        template = await self.template_repo.get_latest_for_regulation(regulation.id)
        if template is None:
            raise ValueError("No compliance template found for regulation")

        tasks = await self.template_repo.list_tasks(template.id)
        checklist_tasks: list[ComplianceTask] = []
        for task in tasks:
            due_date = date.today() + timedelta(days=task.default_due_days)
            checklist_tasks.append(
                ComplianceTask(
                    title=task.title,
                    description=task.description,
                    required_docs=task.required_docs,
                    due_date=due_date,
                    risk_level=task.risk_level,
                )
            )

        return ComplianceChecklist(
            regulation_code=regulation.code,
            regulation_title=regulation.title,
            template_name=template.name,
            template_version=template.version,
            tasks=checklist_tasks,
        )
