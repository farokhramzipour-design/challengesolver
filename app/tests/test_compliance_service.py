import pytest

from app.models.compliance_task_template import ComplianceTaskTemplate
from app.models.compliance_template import ComplianceTemplate
from app.models.enums import RiskLevel
from app.models.regulation import Regulation
from app.schemas.compliance import ComplianceGenerateRequest
from app.services.compliance_service import ComplianceService


class FakeRegRepo:
    def __init__(self, regulation):
        self._regulation = regulation

    async def get_by_code(self, _code):
        return self._regulation


class FakeTemplateRepo:
    def __init__(self, template, tasks):
        self._template = template
        self._tasks = tasks

    async def get_latest_for_regulation(self, _regulation_id):
        return self._template

    async def list_tasks(self, _template_id):
        return self._tasks


@pytest.mark.asyncio
async def test_generate_compliance_checklist():
    regulation = Regulation(code="CBAM", title="CBAM", summary=None, region="EU")
    template = ComplianceTemplate(regulation=regulation, name="CBAM Basic", version="v1")
    tasks = [
        ComplianceTaskTemplate(
            template=template,
            title="Collect data",
            description="",
            required_docs=["Doc"],
            default_due_days=7,
            risk_level=RiskLevel.high,
        )
    ]

    service = ComplianceService(session=None)
    service.reg_repo = FakeRegRepo(regulation)
    service.template_repo = FakeTemplateRepo(template, tasks)
    service.shipment_repo = None

    request = ComplianceGenerateRequest(regulation_code="CBAM", destination_country="DE")
    checklist = await service.generate_checklist(request)

    assert checklist.regulation_code == "CBAM"
    assert checklist.template_name == "CBAM Basic"
    assert len(checklist.tasks) == 1
