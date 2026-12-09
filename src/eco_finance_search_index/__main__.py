"""Run a deterministic search across synthetic portfolio activity records."""

from . import PortfolioActivity, PortfolioActivityIndex


def main() -> None:
    index = PortfolioActivityIndex()
    index.add(
        PortfolioActivity(
            event_id="sample-001",
            portfolio_id="sample-portfolio",
            event_type="cash_credit",
            currency="USD",
            amount_minor=25000,
            description="Sample cash activity reconciliation",
        )
    )
    print("Synthetic portfolio activity search:")
    for hit in index.search("cash activity"):
        print(f"score={hit.score} event={hit.activity.event_id} description={hit.activity.description}")


if __name__ == "__main__":
    main()
