from app.db.models.base import Base
from app.db.models.deal import Deal
from app.db.models.proposal_draft import ProposalDraft
from app.db.models.proposal_template import ProposalTemplate
from app.db.models.transcript import Transcript

__all__ = ["Base", "Deal", "Transcript", "ProposalTemplate", "ProposalDraft"]
