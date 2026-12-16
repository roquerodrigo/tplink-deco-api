#!/usr/bin/env python3
"""Inspect or run the Deco app's channel optimization over TMP.

Logs in with the TP-Link ID that owns the mesh. Without an action it only
reads. ``--scan`` runs the network-quality scan the app shows as "Network
Optimization"; ``--optimize`` scans and, if the router found better channels,
moves to them. ``--classic-scan``, ``--classic-optimize`` and ``--ai`` drive the
other two generations, which not every firmware implements.

Usage::

    uv run examples/optimize_channels.py --host 192.168.68.1 --email you@example.com
    uv run examples/optimize_channels.py --scan
    uv run examples/optimize_channels.py --optimize

The password is read from ``DECO_PASSWORD`` in ``.env`` or asked for.
"""

from __future__ import annotations

import argparse
import getpass
import logging
import pathlib
import time

from tplink_deco_api import DecoAppClient, DecoError
from tplink_deco_api._env import load_env

_POLL_SECONDS = 2
_POLL_LIMIT = 40


def _parse_args() -> argparse.Namespace:
    env = load_env(pathlib.Path(__file__).parent.parent / ".env")
    parser = argparse.ArgumentParser(description="Deco channel optimization over TMP")
    parser.add_argument("--host", default=env.get("DECO_HOST", "192.168.68.1"))
    parser.add_argument("--email", default=env.get("DECO_EMAIL", ""))
    parser.add_argument("--password", default=env.get("DECO_PASSWORD", ""))
    parser.add_argument("--scan", action="store_true", help="network-quality scan")
    parser.add_argument(
        "--optimize", action="store_true", help="scan, then move channels if it helps"
    )
    parser.add_argument("--classic-scan", action="store_true", help="classic scan")
    parser.add_argument(
        "--classic-optimize", action="store_true", help="classic optimize after scanning"
    )
    parser.add_argument(
        "--ai",
        choices=["scan", "optimize", "scanAndOptimize"],
        help="start an AI anti-interference operation",
    )
    parser.add_argument("--debug", action="store_true", help="log the TMP exchange")
    return parser.parse_args()


def main() -> None:
    """Print what the router reports and run the requested action."""
    args = _parse_args()
    if args.debug:
        logging.basicConfig(level=logging.DEBUG)
    email = args.email or input("TP-Link ID e-mail: ")
    password = args.password or getpass.getpass("TP-Link ID password: ")
    try:
        with DecoAppClient(args.host, email, password) as app:
            print(f"Device: {app.device}")
            print(f"Components: {dict(app.components)}")
            _report(app)
            if args.scan or args.optimize:
                _quality_scan(app, optimize=args.optimize)
            if args.classic_scan or args.classic_optimize:
                print(f"Scan: {app.optimization.scan()}")
                _wait_for_classic(app)
            if args.classic_optimize:
                app.optimization.optimize()
                print("Optimization requested")
            if args.ai:
                app.optimization.start_anti_interference(args.ai)
                print(f"AI operation {args.ai!r} started")
                time.sleep(_POLL_SECONDS)
                _report(app)
    except DecoError as exc:
        print(f"Error: {exc}")


def _report(app: DecoAppClient) -> None:
    try:
        print(f"Network quality: {app.optimization.get_network_quality()}")
    except DecoError as exc:
        print(f"Network quality unavailable: {exc}")
    # Tried even when the component is not announced: the app takes its
    # component list from the cloud, so the router's own list can be short.
    try:
        print(f"Classic status: {app.optimization.get_status()}")
    except DecoError as exc:
        print(f"Classic status unavailable: {exc}")
    try:
        print(f"AI summary: {app.optimization.get_anti_interference_summary()}")
    except DecoError as exc:
        print(f"AI summary unavailable: {exc}")


def _quality_scan(app: DecoAppClient, *, optimize: bool) -> None:
    app.optimization.start_quality_scan()
    print("Quality scan started")
    for _ in range(_POLL_LIMIT):
        time.sleep(_POLL_SECONDS)  # the app also waits before its first poll
        quality = app.optimization.get_network_quality()
        if not quality.is_scanning:
            break
    else:
        print("Quality scan still running; giving up waiting")
        return
    print(f"Network quality: {quality}")
    if optimize and quality.can_optimize:
        app.optimization.optimize_channels()
        print("Channel optimization requested")
    elif optimize:
        print("Channels already optimal; nothing to do")


def _wait_for_classic(app: DecoAppClient) -> None:
    for _ in range(_POLL_LIMIT):
        status = app.optimization.get_status()
        if not status.is_scanning:
            print(f"Classic status: {status}")
            return
        time.sleep(_POLL_SECONDS)


if __name__ == "__main__":
    main()
