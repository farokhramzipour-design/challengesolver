from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.compliance_task_template import ComplianceTaskTemplate
from app.models.compliance_template import ComplianceTemplate


class ComplianceTemplateRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_latest_for_regulation(self, regulation_id: int) -> ComplianceTemplate | None:
        result = await self.session.execute(
            select(ComplianceTemplate)
            .where(ComplianceTemplate.regulation_id == regulation_id)
            .order_by(desc(ComplianceTemplate.created_at))
        )
        return result.scalars().first()

    async def list_tasks(self, template_id: int) -> list[ComplianceTaskTemplate]:
        result = await self.session.execute(
            select(ComplianceTaskTemplate).where(ComplianceTaskTemplate.template_id == template_id)
        )
        return list(result.scalars().all())
