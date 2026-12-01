"""Pydantic schemas for Ingestion, Knowledge Graph, Agentic Retrieval, and Evaluation."""

from enum import Enum
from typing import Any, Literal
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Ingestion Schemas
# ---------------------------------------------------------------------------

class DocumentChunk(BaseModel):
    """A heading-aware section chunk extracted from a Markdown or PDF file."""

    chunk_id: str
    source_file: str
    category: str
    title: str
    heading_path: str
    text: str
    content_hash: str
    char_count: int = 0


# ---------------------------------------------------------------------------
# Knowledge Graph Extraction Schemas (Gemini Structured Output)
# ---------------------------------------------------------------------------

class EntityType(str, Enum):
    MODULE = "MODULE"
    API = "API"
    POLICY = "POLICY"
    ERROR_INCIDENT = "ERROR_INCIDENT"
    CONFIG = "CONFIG"
    DATA_STORE = "DATA_STORE"
    DECISION_ADR = "DECISION_ADR"


class RelationType(str, Enum):
    DEPENDS_ON = "DEPENDS_ON"
    CALLS = "CALLS"
    CONFLICTS_WITH = "CONFLICTS_WITH"
    REPLACES = "REPLACES"
    ENFORCES = "ENFORCES"
    CAUSED_BY = "CAUSED_BY"
    MITIGATED_BY = "MITIGATED_BY"
    USES_CONFIG = "USES_CONFIG"
    AFFECTS = "AFFECTS"


class ExtractedEntity(BaseModel):
    name: str = Field(
        description="Canonical name of the entity, e.g. 'PaymentGateway', 'POL-FRD-02', 'POST /v2/charges'"
    )
    entity_type: EntityType
    summary: str = Field(
        description="Concise 1-2 sentence summary grounded strictly in the document text"
    )
    aliases: list[str] = Field(
        default_factory=list,
        description="Alternative names, codes, or abbreviations used in the text",
    )


class ExtractedRelation(BaseModel):
    source: str = Field(
        description="Exact name of the source entity (must match an entity in entities)"
    )
    relation: RelationType
    target: str = Field(
        description="Exact name of the target entity (must match an entity in entities)"
    )
    evidence: str = Field(
        description="Single concise sentence explaining the relationship from the source text"
    )


class DocumentExtraction(BaseModel):
    """Structured extraction result for one technical document or section."""

    entities: list[ExtractedEntity] = Field(default_factory=list)
    relations: list[ExtractedRelation] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Agentic Retrieval Schemas (LangGraph Router, Grader, Synthesizer)
# ---------------------------------------------------------------------------

ToolName = Literal["vector_search", "graph_neighbors", "read_wiki_page"]


class ToolCallRequest(BaseModel):
    tool_name: ToolName
    query: str = Field(
        default="",
        description="Search query for vector_search, entity name for graph_neighbors, or page/entity name for read_wiki_page",
    )
    depth: int = Field(
        default=2,
        ge=1,
        le=3,
        description="Traversal depth for graph_neighbors (1-3). Ignored by other tools.",
    )
    top_k: int = Field(
        default=5,
        ge=1,
        le=8,
        description="Number of chunks for vector_search. Ignored by other tools.",
    )
    rationale: str = Field(
        description="Brief explanation of why this tool call helps answer the question"
    )


class RouterDecision(BaseModel):
    strategy: Literal["LOCAL_VECTOR", "GRAPH_MULTIHOP", "HYBRID", "DIRECT_ABSTAIN"]
    reasoning: str = Field(description="Concise routing explanation")
    tool_calls: list[ToolCallRequest] = Field(
        default_factory=list,
        max_length=3,
        description="1 to 3 targeted tool calls to execute in this step",
    )


class GraderDecision(BaseModel):
    verdict: Literal["SUFFICIENT", "NEED_MORE_INFO", "OUT_OF_SCOPE"]
    reasoning: str = Field(description="Why current evidence is sufficient, incomplete, or out-of-scope")
    missing_info: str = Field(
        default="",
        description="Specific missing hop, entity, or fact needed if verdict is NEED_MORE_INFO",
    )
    suggested_next_query: str = Field(
        default="",
        description="Rewritten search query or entity name for the next step",
    )
    suggested_entities: list[str] = Field(
        default_factory=list,
        description="Candidate entity names to traverse on the graph or read in the wiki",
    )


class SynthesizedAnswer(BaseModel):
    answer: str = Field(
        description="Clear, well-structured answer in the same language as the user question, strictly grounded in retrieved evidence"
    )
    citations: list[str] = Field(
        default_factory=list,
        description="List of source files and [[Wiki_Page]] references supporting the answer",
    )
    abstained: bool = Field(
        default=False,
        description="True if the documentation does not contain the requested information",
    )


# ---------------------------------------------------------------------------
# Evaluation Benchmark Schemas
# ---------------------------------------------------------------------------

QuestionCategory = Literal["single_hop", "multi_hop", "out_of_scope"]


class EvalCase(BaseModel):
    id: str
    category: QuestionCategory
    question: str
    reference_answer: str
    required_facts: list[str] = Field(default_factory=list)
    expected_entities: list[str] = Field(default_factory=list)
    should_abstain: bool = False


class JudgeScore(BaseModel):
    correctness: float = Field(
        ge=0.0,
        le=1.0,
        description="Score from 0.0 to 1.0 measuring factual accuracy and coverage of required_facts",
    )
    groundedness: float = Field(
        ge=0.0,
        le=1.0,
        description="Score from 0.0 to 1.0 measuring absence of hallucination (1.0 = zero hallucination / proper abstention)",
    )
    hallucinated: bool = Field(
        description="True if the answer invents facts or policies not present in the reference/docs"
    )
    explanation: str = Field(description="Concise justification for the scores")


class EvalResultRecord(BaseModel):
    case_id: str
    category: QuestionCategory
    question: str
    baseline_answer: str
    baseline_score: JudgeScore
    baseline_tokens: int
    baseline_latency_sec: float
    agent_answer: str
    agent_score: JudgeScore
    agent_tokens: int
    agent_latency_sec: float
    agent_steps: int
    agent_visited_nodes: list[str] = Field(default_factory=list)
    extra: dict[str, Any] = Field(default_factory=dict)
