import argparse

from . import checkout_lfs


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Fetch and check out Git LFS content in the current repository."
    )
    parser.parse_args(argv)
    checkout_lfs()


if __name__ == "__main__":
    main()
