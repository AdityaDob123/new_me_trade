from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.market_service import get_market_summary, get_latest_signals


def main():
    summary = get_market_summary()
    signals = get_latest_signals()

    assert summary, "Market summary is empty. Run python scripts/run_pipeline.py first."
    assert signals, "Signals are empty. Run python scripts/run_pipeline.py first."

    print("✅ Smoke test passed.")
    print("Sample summary:", summary[0])
    print("Sample signal:", signals[0])


if __name__ == "__main__":
    main()
