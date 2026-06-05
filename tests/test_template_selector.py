from app.db.models.proposal_template import ProposalTemplate
from app.schemas.llm import DiscoveryExtraction
from app.services.template_selector import TemplateSelector


def test_selector_prefers_relevant_template() -> None:
    selector = TemplateSelector()
    templates = [
        ProposalTemplate(name="Voice", service_line="voice ai", industries=["healthcare"], tags=["twilio"]),
        ProposalTemplate(
            name="Proposal",
            service_line="AI proposal automation",
            industries=["agency"],
            tags=["proposal", "sow", "transcript"],
        ),
    ]
    extraction = DiscoveryExtraction(
        executive_summary="Automate discovery-call transcript analysis and proposal drafting",
        pain_points=["Manual proposal drafting is slow"],
        business_goals=["Reduce turnaround time"],
        deliverables=["Automated proposal and SOW draft generation"],
        service_line="AI proposal automation",
        proposal_title="Proposal Automation",
    )
    result = selector.select(templates, extraction)
    assert result.template.name == "Proposal"
    assert result.score > 0
