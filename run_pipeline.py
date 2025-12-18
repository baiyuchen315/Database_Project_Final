from __future__ import annotations

def main() -> int:
    # Backwards-compatible wrapper.
    # The assignment-spec script is: database/seed_data.py
    from database.seed_data import main as seed_main

    return int(seed_main())


if __name__ == "__main__":
    raise SystemExit(main())


