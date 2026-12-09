"""Sprint 3.5: Domain-Specific Human Judgement Modules."""

from parashar.astrocore.domain_judgement.career import judge_career
from parashar.astrocore.domain_judgement.education import judge_education
from parashar.astrocore.domain_judgement.family import judge_family
from parashar.astrocore.domain_judgement.marriage import judge_marriage
from parashar.astrocore.domain_judgement.wealth import judge_wealth

__all__ = [
    "judge_career",
    "judge_education",
    "judge_family",
    "judge_marriage",
    "judge_wealth",
]
