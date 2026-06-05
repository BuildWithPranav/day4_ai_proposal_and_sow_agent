from dataclasses import dataclass

from app.db.models.proposal_template import ProposalTemplate
from app.schemas.llm import DiscoveryExtraction


@dataclass(slots=True)
class TemplateSelectionResult:
    template: ProposalTemplate
    score: int
    reasons: list[str]


class TemplateSelector:
    def select(self, templates: list[ProposalTemplate], extraction: DiscoveryExtraction) -> TemplateSelectionResult:
        if not templates:
            raise ValueError("No proposal templates available")

        corpus = " ".join(
            [
                extraction.service_line,
                extraction.executive_summary,
                *extraction.pain_points,
                *extraction.business_goals,
                *extraction.deliverables,
                extraction.client_company or "",
            ]
        ).lower()
        best_template = templates[0]
        best_score = -1
        best_reasons = ["Fallback to first available template"]

        for template in templates:
            score = 0
            reasons: list[str] = []
            if template.service_line.lower() in corpus:
                score += 5
                reasons.append(f"service_line_match:{template.service_line}")

            for industry in template.industries:
                if industry.lower() in corpus:
                    score += 3
                    reasons.append(f"industry_match:{industry}")

            tag_hits = [tag for tag in template.tags if tag.lower() in corpus]
            if tag_hits:
                score += len(tag_hits) * 2
                reasons.extend([f"tag_match:{tag}" for tag in tag_hits])

            if score > best_score:
                best_template = template
                best_score = score
                best_reasons = reasons or ["Lowest-confidence fallback template"]

        return TemplateSelectionResult(template=best_template, score=best_score, reasons=best_reasons)
