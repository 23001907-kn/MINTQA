"""Phase 01 data contracts; provenance and review states are explicit."""
from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator

NonEmpty = Annotated[str, Field(min_length=1, pattern=r".*\S.*")]
HopCount = Annotated[int, Field(strict=True, ge=1, le=4)]


class Schema(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, validate_assignment=True)


class KnowledgeFact(Schema):
    fact_id: NonEmpty
    subject_id: NonEmpty
    subject_vi: NonEmpty
    relation_id: NonEmpty
    relation_vi: NonEmpty
    # None identifies a literal object; object_vi holds its lexical value.
    object_id: NonEmpty | None = None
    object_vi: NonEmpty
    source_url: HttpUrl | None = None
    source_language: NonEmpty | None = None
    source_type: NonEmpty | None = None
    retrieved_at: datetime | None = None
    snapshot_date: date | None = None
    evidence_status: Literal["missing", "unverified", "verified"] = "missing"

    object_datatype: str | None = None
    original_object_value: dict | str | None = None
    wikipedia_url: HttpUrl | None = None
    wikipedia_revision_id: int | None = None
    statement_rank: Literal["normal", "preferred"] | None = None
    statement_id: str | None = None
    qualifiers: dict = Field(default_factory=dict)
    references: list = Field(default_factory=list)
    domain: str | None = None
    temporal_class: Literal["STABLE_CANDIDATE", "TEMPORALLY_QUALIFIED", "TEMPORAL_CONTEXT_UNKNOWN", "CONFLICTED", "UNSUPPORTED"] | None = None
    qa_eligible: bool = False
    subject_aliases_vi: list[str] = Field(default_factory=list)
    object_aliases_vi: list[str] = Field(default_factory=list)
    subject_original_labels: dict = Field(default_factory=dict)
    object_original_labels: dict = Field(default_factory=dict)
    statement_ids: list[str] = Field(default_factory=list)
    verification_provenance: dict | None = None

    @model_validator(mode="after")
    def evidence_consistency(self):
        if self.evidence_status == "verified" and (not self.source_url or not self.source_language or not self.source_type or not self.retrieved_at):
            raise ValueError("verified evidence requires URL, language, source type and retrieval time")
        return self


class FactChain(Schema):
    chain_id: NonEmpty
    num_hops: HopCount
    fact_ids: list[NonEmpty]
    entity_path: list[NonEmpty]
    start_entity_id: NonEmpty
    # None allows the last node to be a literal value, represented in entity_path.
    answer_entity_id: NonEmpty | None = None
    validation_status: Literal["pending", "valid", "invalid"] = "pending"
    relation_path: list[NonEmpty] = Field(default_factory=list)
    answer_literal: dict | None = None
    domain_labels: list[str] = Field(default_factory=list)
    temporal_compatibility: Literal["NOT_REQUIRED", "COMPATIBLE", "INCOMPATIBLE", "UNKNOWN"] = "UNKNOWN"
    temporal_rule: str | None = None
    temporal_reason: str | None = None
    temporal_dependencies: list[str] = Field(default_factory=list)
    semantic_status: Literal["SEMANTICALLY_PLAUSIBLE", "SEMANTICALLY_AMBIGUOUS", "SEMANTICALLY_REDUNDANT", "NEEDS_EXPERT_REVIEW"] | None = None
    semantic_notes: list[str] = Field(default_factory=list)
    possible_multiple_answers: bool = False
    structural_status: Literal["VALID", "INVALID"] = "VALID"
    structural_shortcut: bool = False
    semantic_shortcut_status: Literal["UNKNOWN", "NOT_EVALUATED"] = "NOT_EVALUATED"
    fact_review_statuses: list[str] = Field(default_factory=list)
    evidence_statuses: list[str] = Field(default_factory=list)
    conflicting_fact_ids: list[str] = Field(default_factory=list)
    review_status: Literal["PENDING_REVIEW", "NEEDS_TEMPORAL_CONTEXT", "CONFLICTED", "STRUCTURALLY_INVALID"] = "PENDING_REVIEW"
    qa_eligible: bool = False
    source_run_id: str | None = None

    @model_validator(mode="after")
    def check_path(self):
        if len(self.fact_ids) != self.num_hops or len(set(self.fact_ids)) != len(self.fact_ids):
            raise ValueError("fact_ids must contain one distinct reference per hop")
        if len(self.entity_path) != self.num_hops + 1:
            raise ValueError("entity_path must contain num_hops + 1 nodes")
        if self.entity_path[0] != self.start_entity_id:
            raise ValueError("start_entity_id must match the first path node")
        if self.answer_entity_id is not None and self.entity_path[-1] != self.answer_entity_id:
            raise ValueError("answer_entity_id must match the final path node")
        if self.relation_path and len(self.relation_path) != self.num_hops:
            raise ValueError("relation_path must match num_hops")
        if self.answer_literal is not None and self.answer_entity_id is not None:
            raise ValueError("answer cannot be both entity and literal")
        if self.qa_eligible:
            raise ValueError("Phase 03A chains cannot be QA eligible")
        return self


class QASample(Schema):
    sample_id: NonEmpty
    question_vi: NonEmpty
    answer_id: NonEmpty | None = None
    answer_vi: NonEmpty
    answer_aliases_vi: list[NonEmpty] = Field(default_factory=list)
    num_hops: HopCount
    chain_id: NonEmpty
    subquestions_vi: list[NonEmpty] = Field(default_factory=list)
    subanswers: list[NonEmpty] = Field(default_factory=list)
    evidence_urls: list[HttpUrl] = Field(default_factory=list)
    knowledge_type: NonEmpty | None = None
    review_status: Literal["pending", "accepted", "rejected", "needs_revision"] = "pending"
    split: Literal["train", "validation", "test"] | None = None

    @model_validator(mode="after")
    def check_subquestions(self):
        if bool(self.subquestions_vi) != bool(self.subanswers):
            raise ValueError("subquestions and subanswers must be provided together")
        if self.subquestions_vi and (len(self.subquestions_vi) != self.num_hops or len(self.subanswers) != self.num_hops):
            raise ValueError("subquestions and subanswers must match num_hops")
        return self


class ValidationRecord(Schema):
    sample_id: NonEmpty
    validation_type: NonEmpty
    status: Literal["pending", "passed", "failed"] = "pending"
    error_codes: list[NonEmpty] = Field(default_factory=list)
    reviewer: NonEmpty | None = None
    reviewed_at: datetime | None = None


def validate_chain_references(chain: FactChain, facts: list[KnowledgeFact]) -> None:
    """Check references and directed adjacency against the supplied fact collection.

    A literal may only occur at the end and is matched by its lexical value.
    """
    by_id = {fact.fact_id: fact for fact in facts}
    if len(by_id) != len(facts):
        raise ValueError("duplicate fact_id in fact collection")
    for index, fact_id in enumerate(chain.fact_ids):
        fact = by_id.get(fact_id)
        if fact is None:
            raise ValueError(f"unknown fact reference: {fact_id}")
        if fact.subject_id != chain.entity_path[index]:
            raise ValueError("fact subject does not match path")
        target = fact.object_id if fact.object_id is not None else fact.object_vi
        if target != chain.entity_path[index + 1]:
            raise ValueError("fact object does not match path")
        if fact.object_id is None and (index != chain.num_hops - 1 or chain.answer_entity_id is not None):
            raise ValueError("literal must be the final node and have no answer entity ID")
        if index == chain.num_hops - 1 and fact.object_id is not None and chain.answer_entity_id != fact.object_id:
            raise ValueError("entity answer ID must match the final fact")
