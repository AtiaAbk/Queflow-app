#!/usr/bin/env python3
"""CLI entrypoint for the Kiuee Desktop & Voice Assistant (`python kiuee.py`)."""

from __future__ import annotations

import argparse

from queflow.config import load_config
from queflow.desktop.assistant import KiueeDesktopAssistant


