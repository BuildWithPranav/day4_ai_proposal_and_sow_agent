import json
import logging
import re
from textwrap import dedent

from openai import AsyncOpenAI

from app.core.config import Settings
from app.schemas.llm import DiscoveryExtraction

logger = logging.getLogger(__name__)


class OpenAIProposalLLM:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = None
        if settings.openai_api_key:
            self.client = AsyncOpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url or None)

    async def extract_requirements(self, transcript: str, company_name: str | None = None) -> DiscoveryExtraction:
        if not self.client:
            return self._heuristic_extract(transcript, company_name)

        prompt = dedent(
            f"""
            You are an expert sales engineer and solutions architect.
            Read the discovery call transcript and extract structured data for a proposal draft.
            Return JSON only with the following keys:
            executive_summary, client_company, client_contact, pain_points, business_goals,
            deliverables, constraints, budget_range, timeline, service_line, urgency_level,
            risk_flags, proposal_title, confidence_score.

            Rules:
            - pain_points, business_goals, deliverables, constraints, risk_flags must be arrays of strings.
            - confidence_score must be a float between 0 and 1.
            - proposal_title should be concise and client-facing.
            - Infer realistic deliverables from the transcript.
            - If a field is unknown, return null or an empty array.

            Company name hint: {company_name or 'unknown'}

            Transcript:
            {transcript}
            """
        ).strip()

        response = await self.client.chat.completions.create(
            model=self.settings.openai_model,
            messages=[
                {"role": "system", "content": "Return valid JSON only. Do not include markdown fences."},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        content = response.choices[0].message.content or "{}"
        data = json.loads(content)
        return DiscoveryExtraction.model_validate(data)

    def _heuristic_extract(self, transcript: str, company_name: str | None = None) -> DiscoveryExtraction:
        lowered = transcript.lower()
        pain_points = self._extract_bullets(transcript, ["pain", "problem", "challenge", "issue", "manual", "slow"])
        goals = self._extract_bullets(transcript, ["goal", "need", "want", "outcome", "improve", "reduce"])
        deliverables = self._derive_deliverables(lowered)
        constraints = self._extract_bullets(transcript, ["constraint", "must", "can't", "cannot", "compliance"])
        budget_range = self._extract_first(r"(?:budget|spend|pricing)[^\n\r:]*[:\-]?\s*([^\n\r\.]+)", transcript)
        timeline = self._extract_first(r"(?:timeline|launch|go-live|deadline)[^\n\r:]*[:\-]?\s*([^\n\r\.]+)", transcript)
        urgency_level = "high" if any(word in lowered for word in ["urgent", "asap", "this week", "immediately"]) else "medium"
        risk_flags = []
        if "legal" in lowered or "compliance" in lowered:
            risk_flags.append("Requires legal/compliance review")
        if "custom" in lowered and "integrat" in lowered:
            risk_flags.append("Custom integration complexity present")
        if budget_range is None:
            risk_flags.append("Budget not explicitly confirmed")
        if timeline is None:
            risk_flags.append("Timeline not explicitly confirmed")

        summary = (
            "Client wants to reduce call-to-proposal delay by automating extraction of requirements from sales calls "
            "and generating a high-quality proposal/SOW draft for rapid internal review."
        )
        return DiscoveryExtraction(
            executive_summary=summary,
            client_company=company_name,
            pain_points=pain_points or ["Manual proposal drafting slows down sales momentum"],
            business_goals=goals or ["Reduce proposal turnaround time", "Increase close rate"],
            deliverables=deliverables,
            constraints=constraints,
            budget_range=budget_range,
            timeline=timeline,
            service_line="AI proposal automation",
            urgency_level=urgency_level,
            risk_flags=risk_flags,
            proposal_title=f"{company_name or 'Client'} AI Proposal & SOW Automation",
            confidence_score=0.62,
        )

    @staticmethod
    def _extract_bullets(text: str, keywords: list[str]) -> list[str]:
        lines = [line.strip(" -•\t") for line in text.splitlines() if line.strip()]
        matches = [line for line in lines if any(keyword in line.lower() for keyword in keywords)]
        unique = []
        for item in matches:
            if item not in unique:
                unique.append(item)
        return unique[:6]

    @staticmethod
    def _extract_first(pattern: str, text: str) -> str | None:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            return None
        value = match.group(1).strip(" .,-")
        return value or None

    @staticmethod
    def _derive_deliverables(lowered_transcript: str) -> list[str]:
        deliverables: list[str] = []
        if "proposal" in lowered_transcript or "sow" in lowered_transcript:
            deliverables.append("Automated proposal and SOW draft generation")
        if "slack" in lowered_transcript:
            deliverables.append("Slack approval workflow for ops/sales")
        if "zoom" in lowered_transcript or "fireflies" in lowered_transcript or "transcript" in lowered_transcript:
            deliverables.append("Automated transcript ingestion and requirement extraction")
        if "crm" in lowered_transcript:
            deliverables.append("CRM sync for approved proposal metadata")
        if not deliverables:
            deliverables.extend(
                [
                    "Discovery transcript analysis engine",
                    "Custom proposal/SOW generation pipeline",
                    "Human approval checkpoint before client delivery",
                ]
            )
        return deliverables
