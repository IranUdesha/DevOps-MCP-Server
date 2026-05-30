"""Shared pytest fixtures."""
from __future__ import annotations

from pathlib import Path

import pytest

from src.services.content_service import ContentService


_SAMPLES: dict[str, str] = {
    "python/skills/sample-python-skill.md": """---
id: sample-python-skill
title: Sample Python Skill
type: skill
category: python
tags:
  - python
  - sample
  - skill
version: "1.0"
---

# Sample Python Skill

Body of the sample python skill.
""",
    "python/instructions/sample-python-instruction.md": """---
id: sample-python-instruction
title: Sample Python Instruction
type: instruction
category: python
tags:
  - python
  - sample
  - instruction
version: "1.0"
---

# Sample Python Instruction

Body of the sample python instruction.
""",
    "docker/skills/sample-docker-skill.md": """---
id: sample-docker-skill
title: Sample Docker Skill
type: skill
category: docker
tags:
  - docker
  - sample
  - skill
version: "1.0"
---

# Sample Docker Skill

Body of the sample docker skill.
""",
    "docker/policies/sample-docker-policy.md": """---
id: sample-docker-policy
title: Sample Docker Policy
type: policy
category: docker
tags:
  - docker
  - sample
  - policy
version: "1.0"
---

# Sample Docker Policy

Body of the sample docker policy.
""",
}


@pytest.fixture
def sample_content_dir(tmp_path: Path) -> Path:
    """Create a temporary content directory with sample markdown files."""
    for rel_path, body in _SAMPLES.items():
        target = tmp_path / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")
    return tmp_path


@pytest.fixture
def content_service(sample_content_dir: Path) -> ContentService:
    """ContentService loaded from the sample content directory."""
    return ContentService(content_dir=str(sample_content_dir))
