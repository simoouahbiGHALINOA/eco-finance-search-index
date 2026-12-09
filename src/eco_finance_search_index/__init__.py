"""Deterministic local search over synthetic portfolio activity descriptions."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass

_TOKEN = re.compile(r"[a-z0-9]+")
_EVENT_TYPES = {"cash_credit", "cash_debit", "position_snapshot"}
_CURRENCY = re.compile(r"[A-Z]{3}\Z")


@dataclass(frozen=True)
class PortfolioActivity:
    event_id: str
    portfolio_id: str
    event_type: str
    currency: str
    amount_minor: int
    description: str


@dataclass(frozen=True)
class SearchHit:
    activity: PortfolioActivity
    score: int


class PortfolioActivityIndex:
    """Index sample activity summaries and return stable all-token matches."""

    def __init__(self) -> None:
        self._activities: dict[str, PortfolioActivity] = {}
        self._term_frequencies: dict[str, Counter[str]] = {}
        self._postings: dict[str, set[str]] = defaultdict(set)

    def add(self, activity: PortfolioActivity) -> None:
        _validate_activity(activity)
        normalized = PortfolioActivity(
            event_id=activity.event_id.strip(),
            portfolio_id=activity.portfolio_id.strip(),
            event_type=activity.event_type,
            currency=activity.currency,
            amount_minor=activity.amount_minor,
            description=activity.description.strip(),
        )
        if normalized.event_id in self._activities:
            raise ValueError(f"duplicate activity event id: {normalized.event_id}")
        tokens = Counter(_TOKEN.findall(
            f"{normalized.event_id} {normalized.portfolio_id} "
            f"{normalized.event_type} {normalized.currency} {normalized.description}".lower()
        ))
        self._activities[normalized.event_id] = normalized
        self._term_frequencies[normalized.event_id] = tokens
        for token in tokens:
            self._postings[token].add(normalized.event_id)

    def search(self, query: str) -> list[SearchHit]:
        if not isinstance(query, str):
            raise ValueError("query must be text")
        if len(query) > 240:
            raise ValueError("query must be 240 characters or fewer")
        terms = list(dict.fromkeys(_TOKEN.findall(query.lower())))
        if not terms:
            raise ValueError("query must include at least one letter or number")
        matching_ids: set[str] | None = None
        for term in terms:
            matches = self._postings.get(term, set())
            matching_ids = set(matches) if matching_ids is None else matching_ids & matches
            if not matching_ids:
                return []
        if matching_ids is None:
            return []
        hits = [
            SearchHit(
                activity=self._activities[event_id],
                score=sum(self._term_frequencies[event_id][term] for term in terms),
            )
            for event_id in matching_ids
        ]
        return sorted(hits, key=lambda hit: (-hit.score, hit.activity.event_id))


def _validate_activity(activity: PortfolioActivity) -> None:
    if not isinstance(activity, PortfolioActivity):
        raise ValueError("activity must be a PortfolioActivity record")
    if (
        not isinstance(activity.event_id, str)
        or not activity.event_id.strip()
        or len(activity.event_id.strip()) > 100
    ):
        raise ValueError("event_id is required")
    if (
        not isinstance(activity.portfolio_id, str)
        or not activity.portfolio_id.strip()
        or len(activity.portfolio_id.strip()) > 100
    ):
        raise ValueError("portfolio_id is required")
    if not isinstance(activity.event_type, str) or activity.event_type not in _EVENT_TYPES:
        raise ValueError("unsupported portfolio activity type")
    if not isinstance(activity.currency, str) or _CURRENCY.fullmatch(activity.currency) is None:
        raise ValueError("currency must be three uppercase ASCII letters")
    if (
        isinstance(activity.amount_minor, bool)
        or not isinstance(activity.amount_minor, int)
        or activity.amount_minor < 0
        or activity.amount_minor > 9_223_372_036_854_775_807
    ):
        raise ValueError("amount_minor must be a non-negative signed 64-bit integer")
    if not isinstance(activity.description, str) or not activity.description.strip():
        raise ValueError("description is required")
    if len(activity.description) > 240:
        raise ValueError("description must be 240 characters or fewer")
