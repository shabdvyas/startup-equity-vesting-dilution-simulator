"""Startup dilution + vesting simulator."""
from dataclasses import dataclass

@dataclass
class Round:
    name: str
    investment: float        # Rs
    pre_money_valuation: float
    option_pool_percent: float = 0.0  # pool created pre-money

def simulate_rounds(founders_shares, rounds):
    shares = dict(founders_shares); history = []
    for rnd in rounds:
        total_before = sum(shares.values())
        # Price per share from pre-money valuation on fully diluted shares incl. new pool.
        pool_shares = 0.0
        if rnd.option_pool_percent:
            pool_shares = total_before * rnd.option_pool_percent / (100 - rnd.option_pool_percent)
        price = rnd.pre_money_valuation / (total_before + pool_shares)
        investor_shares = rnd.investment / price
        if pool_shares: shares["Option pool"] = shares.get("Option pool", 0) + pool_shares
        shares[rnd.name] = shares.get(rnd.name, 0) + investor_shares
        total = sum(shares.values())
        history.append((rnd.name, price, {k: v / total * 100 for k, v in shares.items()}))
    return shares, history

def vested_percent(months, total_months=48, cliff_months=12):
    if months < cliff_months: return 0.0
    return min(100.0, months / total_months * 100)

def exit_values(shares, exit_valuation):
    total = sum(shares.values())
    return {name: count / total * exit_valuation for name, count in shares.items()}

def inr(x): return f"Rs {x:,.0f}"

def demo():
    founders = {"Founder A": 6_000_000, "Founder B": 4_000_000}
    rounds = [Round("Seed investors", 20_000_000, 80_000_000, 10),
              Round("Series A", 150_000_000, 600_000_000, 5)]
    shares, history = simulate_rounds(founders, rounds)
    print("=== Startup Equity Dilution Simulator ===")
    for name, price, ownership in history:
        print(f"After {name} (Rs {price:.2f}/share):")
        for holder, percent in sorted(ownership.items(), key=lambda kv: -kv[1]):
            print(f"  {holder}: {percent:.1f}%")
    print("Employee vesting (4yr/1yr cliff):")
    for months in (6, 12, 24, 48):
        print(f"  month {months}: {vested_percent(months):.0f}% vested")
    print("Exit at Rs 100 crore:")
    for holder, value in exit_values(shares, 1_000_000_000).items():
        print(f"  {holder}: {inr(value)}")

if __name__ == "__main__":
    demo()


# ---------------------------------------------------------------------------
# Practical checklist and reporting helpers
# ---------------------------------------------------------------------------
CHECKLIST = [
    "Model option pool before term sheet",
    "Understand liquidation preference separately",
    "Vesting protects all co-founders",
    "Keep cap table updated after every grant",
    "Get independent legal advice on SHA",
]

def print_checklist():
    """Print the practical checklist for this tool."""
    print("\nPractical checklist:")
    for index, item in enumerate(CHECKLIST, start=1):
        print(f"  {index}. {item}")

def checklist_progress(done_indexes):
    """Return completion percentage for checklist items marked done."""
    if not CHECKLIST:
        return 100.0
    done = {i for i in done_indexes if 1 <= i <= len(CHECKLIST)}
    return len(done) / len(CHECKLIST) * 100

def validate_positive(label, value):
    """Shared validation helper for future extensions of this tool."""
    if value is None or value <= 0:
        raise ValueError(f"{label} must be positive")
    return value

if __name__ == "__main__":
    print_checklist()
    print(f"Checklist progress (first 2 done): {checklist_progress([1, 2]):.0f}%")
