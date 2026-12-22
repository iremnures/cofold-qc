import argparse


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="cofold-qc",
        description="Check co-folding structure (.cif/.pdb) and confidence JSON outputs.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="cofold-qc 0.1.0",
    )
    parser.parse_args()


if __name__ == "__main__":
    main()
