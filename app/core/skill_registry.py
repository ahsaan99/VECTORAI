"""
app/core/skill_registry.py

Command Registry, taken straight to Skill Registry: instead of the
assistant brain hardcoding `if text == "open chrome": ...`, every
plugin registers its own skills here - a name, description, category,
permission level, a matcher (does this skill want this text?), and a
handler (do the thing, return (success, reply_text)).

AssistantService only ever calls skill_registry.find(text). It has no
idea Voice's "Open Application" skill exists, let alone what a future
Vision plugin's "Describe Screen" skill would look like - registering
one is the only step a new plugin needs. This is also what lets
Vector answer "what can you do?" for free (see app/skills/core_skills.py).
"""

from dataclasses import dataclass
from typing import Callable


@dataclass
class Skill:
    name: str
    description: str
    category: str
    permission: str  # "low" | "medium" | "high" - how much this skill is allowed to touch
    matcher: Callable[[str], bool]
    handler: Callable[[str], "tuple[bool, str | None]"]


class SkillRegistry:
    def __init__(self):
        self._skills: list[Skill] = []

    def register(self, name: str, description: str, category: str, permission: str,
                 matcher: Callable[[str], bool],
                 handler: Callable[[str], "tuple[bool, str | None]"]) -> None:
        self._skills.append(Skill(name, description, category, permission, matcher, handler))

    def find(self, text: str) -> "Skill | None":
        lowered = text.lower().strip()
        for skill in self._skills:
            if skill.matcher(lowered):
                return skill
        return None

    def list_skills(self) -> "list[Skill]":
        return list(self._skills)


# Single shared instance - plugins import this directly, same pattern as event_bus.
skill_registry = SkillRegistry()
