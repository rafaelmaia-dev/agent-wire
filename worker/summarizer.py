from pydantic import BaseModel, ConfigDict, Field


class AgentBrief(BaseModel):
    """Structured technical brief extracted from a coding-agent news article."""

    model_config = ConfigDict(extra="forbid")

    agent_name: str = Field(
        min_length=1,
        max_length=80,
        description="Name of the coding agent, tool, or ecosystem (e.g., Claude Code, Cursor, OpenAI Codex, MCP).",
    )
    summary_tldr: str = Field(
        min_length=10,
        max_length=600,
        description="Concise technical summary of the new features or changes for developers.",
    )
    has_breaking_changes: bool = Field(
        description="True if the release introduces breaking changes to CLI flags, configs, APIs, or pricing.",
    )
    security_note: str | None = Field(
        default=None,
        max_length=300,
        description="Security, sandbox, permission, or CVE alert mentioned in the article, if any.",
    )
    quick_try_snippet: str | None = Field(
        default=None,
        max_length=300,
        description="Short CLI command or drop-in config snippet mentioned in the article to try the feature, if any.",
    )

