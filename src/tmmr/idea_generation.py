from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha256
from typing import Protocol

from tmmr.retrieval import RetrievalGateway
from tmmr.schemas import IdeaCard, RetrievalRequest, RetrievalResult


@dataclass
class IdeaGenerationState:
    request: RetrievalRequest
    hook_results: list[RetrievalResult] = field(default_factory=list)
    selected_hooks: list[RetrievalResult] = field(default_factory=list)
    problem_map: dict[str, str] = field(default_factory=dict)
    generation_operators: list[str] = field(default_factory=list)
    idea_cards: list[IdeaCard] = field(default_factory=list)


class IdeaGraphNode(Protocol):
    def run(self, state: IdeaGenerationState, gateway: RetrievalGateway) -> IdeaGenerationState:
        pass


class ProblemCartographerNode:
    def run(self, state: IdeaGenerationState, gateway: RetrievalGateway) -> IdeaGenerationState:
        state.hook_results = gateway.query_idea_hooks(
            state.request.model_copy(update={"query_type": "idea_hooks"})
        )
        if state.hook_results:
            first = state.hook_results[0]
            state.problem_map = {
                "outcome": str(first.payload.get("problem_text", "Unresolved problem")),
                "stress": "operational stability",
                "location": "buried interface",
                "material_system": "perovskite solar cell",
            }
        return state


class IdeaHookSelectionNode:
    def run(self, state: IdeaGenerationState, gateway: RetrievalGateway) -> IdeaGenerationState:
        _ = gateway
        state.selected_hooks = state.hook_results[: state.request.max_results]
        return state


class TradeoffSplitterNode:
    def run(self, state: IdeaGenerationState, gateway: RetrievalGateway) -> IdeaGenerationState:
        _ = gateway
        state.generation_operators.append("tradeoff_splitter")
        return state


class FunctionalEquivalentNode:
    def run(self, state: IdeaGenerationState, gateway: RetrievalGateway) -> IdeaGenerationState:
        _ = gateway
        state.generation_operators.append("functional_equivalent")
        return state


class LocationTransferNode:
    def run(self, state: IdeaGenerationState, gateway: RetrievalGateway) -> IdeaGenerationState:
        _ = gateway
        state.generation_operators.append("location_transfer")
        return state


class IdeaDeveloperNode:
    def run(self, state: IdeaGenerationState, gateway: RetrievalGateway) -> IdeaGenerationState:
        _ = gateway
        cards: list[IdeaCard] = []
        for hook_result in state.selected_hooks:
            problem_text = str(hook_result.payload.get("problem_text", "Unresolved problem"))
            opportunity_text = str(hook_result.payload.get("opportunity_text", "Test intervention"))
            source_claim_ids = hook_result.claim_ids or ["unknown-claim"]
            card = IdeaCard(
                idea_id=_stable_id("idea", hook_result.result_id, state.request.run_id),
                cutoff_year=state.request.cutoff_year,
                domain="perovskite solar cells",
                problem={
                    "outcome": problem_text,
                    "stress": "operational stability",
                    "location": "buried interface",
                    "material_system": "perovskite solar cell",
                },
                stress="operational stability",
                location="buried interface",
                material_system="perovskite solar cell",
                mechanism_hypothesis={
                    "source_path": opportunity_text,
                    "target_path": problem_text,
                    "good_path_to_preserve": "charge extraction",
                    "bad_path_to_reduce": "trap-mediated recombination",
                },
                intervention={
                    "intervention_family": "buried-interface passivation transfer",
                    "example_materials_or_processes": "Lewis-base additive, ammonium salt",
                    "process_stage": "interface treatment before absorber deposition",
                },
                evidence_basis=[
                    f"Retrieved hook {hook_result.result_id} from spans "
                    f"{', '.join(hook_result.source_span_ids)}"
                ],
                evidence_plan=[
                    "Compare treated and untreated buried interfaces under matched processing.",
                    "Measure recombination and stability under heat and illumination stress.",
                ],
                controls=[
                    "No-additive control",
                    "Top-interface-only treatment control",
                ],
                risks=[
                    "Passivant may impair charge extraction.",
                    "Processing transfer may change morphology.",
                ],
                supporting_claim_ids=source_claim_ids,
                supporting_mechanism_claim_ids=hook_result.mechanism_claim_ids,
                generation_operators=list(state.generation_operators),
                novelty_at_cutoff="unknown",
                review_status="draft",
            )
            cards.append(card)
        state.idea_cards = cards
        return state


class RedTeamNode:
    def run(self, state: IdeaGenerationState, gateway: RetrievalGateway) -> IdeaGenerationState:
        _ = gateway
        state.idea_cards = [
            card.model_copy(
                update={
                    "risks": _unique(
                        card.risks + ["Mechanism may be correlation rather than causation."]
                    )
                }
            )
            for card in state.idea_cards
        ]
        return state


class IdeaCardValidationNode:
    def run(self, state: IdeaGenerationState, gateway: RetrievalGateway) -> IdeaGenerationState:
        _ = gateway
        state.idea_cards = [
            card.model_copy(update={"review_status": "validated"}) for card in state.idea_cards
        ]
        return state


class IdeaFactoryGraph:
    def __init__(self, gateway: RetrievalGateway) -> None:
        self._gateway = gateway
        self._nodes: list[IdeaGraphNode] = [
            ProblemCartographerNode(),
            IdeaHookSelectionNode(),
            TradeoffSplitterNode(),
            FunctionalEquivalentNode(),
            LocationTransferNode(),
            IdeaDeveloperNode(),
            RedTeamNode(),
            IdeaCardValidationNode(),
        ]

    def run(self, request: RetrievalRequest) -> list[IdeaCard]:
        state = IdeaGenerationState(request=request)
        for node in self._nodes:
            state = node.run(state, self._gateway)
        return state.idea_cards


def _unique(values: list[str]) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for value in values:
        if value not in seen:
            output.append(value)
            seen.add(value)
    return output


def _stable_id(prefix: str, *parts: str) -> str:
    digest = sha256("\x1f".join(parts).encode("utf-8")).hexdigest()[:16]
    return f"{prefix}-{digest}"
