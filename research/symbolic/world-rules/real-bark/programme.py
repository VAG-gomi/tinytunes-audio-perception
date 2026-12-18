#!/usr/bin/env python3
"""Skeleton only: real-bark acquisition manifest gate.

Manifest-only stage. No metadata probe, audio download, ear package,
training, draw, or seed is implemented or authorized here. Always
STOPs (exit 2), even if arguments claim approval, until a separately
authorized acquisition implementation replaces this skeleton under a
fresh owner ruling.
"""
import sys


def main():
    print("STOP: manifest-only skeleton. Owner hash approval, then "
          "separate authorization for metadata probe / acquisition / "
          "ear package / seed are each required. Nothing downloaded, "
          "probed, trained, drawn, or seeded.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
