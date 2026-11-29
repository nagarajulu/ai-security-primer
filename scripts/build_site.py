#!/usr/bin/env python3
"""Static GitHub Pages builder & hardened local preview server for ai-security-primer.

Builds a self-contained static HTML reader site (Markdown + KaTeX + Mermaid +
sidebar navigation + page/section vector PDF export) using only the Python
standard library.

Usage:
    python3 scripts/build_site.py --out dist/site
    python3 scripts/build_site.py --out dist/site --serve 8765
"""
from __future__ import annotations

import argparse
import html
import json
import mimetypes
import re
import shutil
import socket
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
META_RE = re.compile(r"<!--\s*asp:meta\s+(.*?)-->")
ATLAS_ROW_RE = re.compile(r"^\|\s*202\d")

PUBLIC_ROOT_FILES = (
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "CODE_OF_CONDUCT.md",
    "LICENSE",
    "LICENSE-CODE",
    "CITATION.cff",
)

PUBLIC_DIRS = (
    "00-start-here",
    "01-security-fundamentals",
    "02-how-ai-and-agents-work",
    "03-why-ai-breaks-security",
    "04-attack-classes",
    "05-classic-ml-attacks",
    "06-breach-anatomies",
    "07-defenses",
    "08-system-design",
    "09-practice",
    "diagrams",
    "templates",
    "translations",
    "labs",
)

REPO_URL = "https://github.com/nagarajulu/ai-security-primer"

CSP_META = (
    "default-src 'none'; "
    "script-src 'self' https://cdn.jsdelivr.net 'unsafe-inline'; "
    "style-src 'self' https://cdn.jsdelivr.net 'unsafe-inline'; "
    "font-src https://cdn.jsdelivr.net data:; "
    "img-src 'self' https://img.shields.io data:; "
    "connect-src 'self' https://cdn.jsdelivr.net; "
    "base-uri 'self'; "
    "form-action 'none'"
)

INDEX_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <script>
    try {
      var savedScheme = localStorage.getItem("color-scheme");
      if (savedScheme === "light" || savedScheme === "dark") {
        document.querySelector('meta[name="color-scheme"]').content = savedScheme;
      }
    } catch (_) {}
  </script>
  <meta http-equiv="Content-Security-Policy" content="__CSP_META__">
  <title>The AI Security Primer</title>
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%9B%A1%EF%B8%8F%3C/text%3E%3C/svg%3E">
  <link rel="stylesheet"
        href="https://cdn.jsdelivr.net/npm/katex@0.16.21/dist/katex.min.css"
        integrity="sha384-zh0CIslj+VczCZtlzBcjt5ppRcsAmDnRem7ESsYwWwg3m/OaJ2l4x7YBZl9Kxxib"
        crossorigin="anonymous">
  <style>
    :root {
      color-scheme: light dark;
      &:has(> head > meta[name="color-scheme"][content="dark"]) { color-scheme: dark; }
      &:has(> head > meta[name="color-scheme"][content="light"]) { color-scheme: light; }

      --bg-light: #ffffff;
      --bg-dark: #0d1117;
      --bg-side-light: #f6f8fa;
      --bg-side-dark: #161b22;
      --bg-code-light: #f6f8fa;
      --bg-code-dark: #161b22;
      --fg-light: #1f2328;
      --fg-dark: #e6edf3;
      --muted-light: #57606a;
      --muted-dark: #8b949e;
      --border-light: #d0d7de;
      --border-dark: #30363d;
      --accent-light: #0969da;
      --accent-dark: #58a6ff;
      --hover-light: #eaeef2;
      --hover-dark: #21262d;
      --active-bg-light: #ddf4ff;
      --active-bg-dark: #122d4f;
      --active-fg-light: #0550ae;
      --active-fg-dark: #79c0ff;
      --topbar-bg-light: rgba(255, 255, 255, 0.94);
      --topbar-bg-dark: rgba(13, 17, 23, 0.94);
      --blockquote-fg-light: #57606a;
      --blockquote-fg-dark: #8b949e;
      --tr-alt-light: #f6f8fa;
      --tr-alt-dark: #161b22;
      --mermaid-bg-light: #ffffff;
      --mermaid-bg-dark: #161b22;

      --note-bg-light: #ddf4ff; --note-bg-dark: #0c2d48; --note-bd-light: #0969da; --note-bd-dark: #58a6ff;
      --tip-bg-light: #dafbe1; --tip-bg-dark: #0f2d1b; --tip-bd-light: #1a7f37; --tip-bd-dark: #3fb950;
      --imp-bg-light: #fbefff; --imp-bg-dark: #27153a; --imp-bd-light: #8250df; --imp-bd-dark: #a371f7;
      --warn-bg-light: #fff8c5; --warn-bg-dark: #332404; --warn-bd-light: #9a6700; --warn-bd-dark: #d29922;
      --caut-bg-light: #ffebe9; --caut-bg-dark: #3b1216; --caut-bd-light: #cf222e; --caut-bd-dark: #f85149;

      --bg: var(--bg-light);
      --bg-side: var(--bg-side-light);
      --bg-code: var(--bg-code-light);
      --fg: var(--fg-light);
      --muted: var(--muted-light);
      --border: var(--border-light);
      --accent: var(--accent-light);
      --hover: var(--hover-light);
      --active-bg: var(--active-bg-light);
      --active-fg: var(--active-fg-light);
      --topbar-bg: var(--topbar-bg-light);
      --blockquote-fg: var(--blockquote-fg-light);
      --tr-alt: var(--tr-alt-light);
      --mermaid-bg: var(--mermaid-bg-light);
      --note-bg: var(--note-bg-light); --note-bd: var(--note-bd-light);
      --tip-bg: var(--tip-bg-light); --tip-bd: var(--tip-bd-light);
      --imp-bg: var(--imp-bg-light); --imp-bd: var(--imp-bd-light);
      --warn-bg: var(--warn-bg-light); --warn-bd: var(--warn-bd-light);
      --caut-bg: var(--caut-bg-light); --caut-bd: var(--caut-bd-light);
      --sidebar-w: 312px;
      --scroll-thumb: #6b6b6b;
      --scroll-track: #eeeeee;
    }

    @media (prefers-color-scheme: dark) {
      :root {
        --bg: var(--bg-dark);
        --bg-side: var(--bg-side-dark);
        --bg-code: var(--bg-code-dark);
        --fg: var(--fg-dark);
        --muted: var(--muted-dark);
        --border: var(--border-dark);
        --accent: var(--accent-dark);
        --hover: var(--hover-dark);
        --active-bg: var(--active-bg-dark);
        --active-fg: var(--active-fg-dark);
        --topbar-bg: var(--topbar-bg-dark);
        --blockquote-fg: var(--blockquote-fg-dark);
        --tr-alt: var(--tr-alt-dark);
        --mermaid-bg: var(--mermaid-bg-dark);
        --note-bg: var(--note-bg-dark); --note-bd: var(--note-bd-dark);
        --tip-bg: var(--tip-bg-dark); --tip-bd: var(--tip-bd-dark);
        --imp-bg: var(--imp-bg-dark); --imp-bd: var(--imp-bd-dark);
        --warn-bg: var(--warn-bg-dark); --warn-bd: var(--warn-bd-dark);
        --caut-bg: var(--caut-bg-dark); --caut-bd: var(--caut-bd-dark);
        --scroll-thumb: #8a8a8a;
        --scroll-track: #222222;
      }
    }

    :root:has(> head > meta[name="color-scheme"][content="dark"]) {
      --bg: var(--bg-dark);
      --bg-side: var(--bg-side-dark);
      --bg-code: var(--bg-code-dark);
      --fg: var(--fg-dark);
      --muted: var(--muted-dark);
      --border: var(--border-dark);
      --accent: var(--accent-dark);
      --hover: var(--hover-dark);
      --active-bg: var(--active-bg-dark);
      --active-fg: var(--active-fg-dark);
      --topbar-bg: var(--topbar-bg-dark);
      --blockquote-fg: var(--blockquote-fg-dark);
      --tr-alt: var(--tr-alt-dark);
      --mermaid-bg: var(--mermaid-bg-dark);
      --note-bg: var(--note-bg-dark); --note-bd: var(--note-bd-dark);
      --tip-bg: var(--tip-bg-dark); --tip-bd: var(--tip-bd-dark);
      --imp-bg: var(--imp-bg-dark); --imp-bd: var(--imp-bd-dark);
      --warn-bg: var(--warn-bg-dark); --warn-bd: var(--warn-bd-dark);
      --caut-bg: var(--caut-bg-dark); --caut-bd: var(--caut-bd-dark);
      --scroll-thumb: #8a8a8a;
      --scroll-track: #222222;
    }

    :root:has(> head > meta[name="color-scheme"][content="light"]) {
      --bg: var(--bg-light);
      --bg-side: var(--bg-side-light);
      --bg-code: var(--bg-code-light);
      --fg: var(--fg-light);
      --muted: var(--muted-light);
      --border: var(--border-light);
      --accent: var(--accent-light);
      --hover: var(--hover-light);
      --active-bg: var(--active-bg-light);
      --active-fg: var(--active-fg-light);
      --topbar-bg: var(--topbar-bg-light);
      --blockquote-fg: var(--blockquote-fg-light);
      --tr-alt: var(--tr-alt-light);
      --mermaid-bg: var(--mermaid-bg-light);
      --note-bg: var(--note-bg-light); --note-bd: var(--note-bd-light);
      --tip-bg: var(--tip-bg-light); --tip-bd: var(--tip-bd-light);
      --imp-bg: var(--imp-bg-light); --imp-bd: var(--imp-bd-light);
      --warn-bg: var(--warn-bg-light); --warn-bd: var(--warn-bd-light);
      --caut-bg: var(--caut-bg-light); --caut-bd: var(--caut-bd-light);
      --scroll-thumb: #6b6b6b;
      --scroll-track: #eeeeee;
    }

    @supports (color: light-dark(white, black)) {
      :root {
        --bg: light-dark(var(--bg-light), var(--bg-dark));
        --bg-side: light-dark(var(--bg-side-light), var(--bg-side-dark));
        --bg-code: light-dark(var(--bg-code-light), var(--bg-code-dark));
        --fg: light-dark(var(--fg-light), var(--fg-dark));
        --muted: light-dark(var(--muted-light), var(--muted-dark));
        --border: light-dark(var(--border-light), var(--border-dark));
        --accent: light-dark(var(--accent-light), var(--accent-dark));
        --hover: light-dark(var(--hover-light), var(--hover-dark));
        --active-bg: light-dark(var(--active-bg-light), var(--active-bg-dark));
        --active-fg: light-dark(var(--active-fg-light), var(--active-fg-dark));
        --topbar-bg: light-dark(var(--topbar-bg-light), var(--topbar-bg-dark));
        --blockquote-fg: light-dark(var(--blockquote-fg-light), var(--blockquote-fg-dark));
        --tr-alt: light-dark(var(--tr-alt-light), var(--tr-alt-dark));
        --mermaid-bg: light-dark(var(--mermaid-bg-light), var(--mermaid-bg-dark));
        --note-bg: light-dark(var(--note-bg-light), var(--note-bg-dark));
        --note-bd: light-dark(var(--note-bd-light), var(--note-bd-dark));
        --tip-bg: light-dark(var(--tip-bg-light), var(--tip-bg-dark));
        --tip-bd: light-dark(var(--tip-bd-light), var(--tip-bd-dark));
        --imp-bg: light-dark(var(--imp-bg-light), var(--imp-bg-dark));
        --imp-bd: light-dark(var(--imp-bd-light), var(--imp-bd-dark));
        --warn-bg: light-dark(var(--warn-bg-light), var(--warn-bg-dark));
        --warn-bd: light-dark(var(--warn-bd-light), var(--warn-bd-dark));
        --caut-bg: light-dark(var(--caut-bg-light), var(--caut-bg-dark));
        --caut-bd: light-dark(var(--caut-bd-light), var(--caut-bd-dark));
        --scroll-thumb: light-dark(#6b6b6b, #8a8a8a);
        --scroll-track: light-dark(#eeeeee, #222222);
      }
    }

    * { box-sizing: border-box; }
    html {
      accent-color: var(--accent);
      scrollbar-color: var(--scroll-thumb) var(--scroll-track);
    }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
      color: var(--fg);
      background: var(--bg);
      line-height: 1.6;
    }

    .layout { display: flex; min-height: 100vh; }

    aside.sidebar {
      width: var(--sidebar-w);
      flex: 0 0 var(--sidebar-w);
      background: var(--bg-side);
      border-right: 1px solid var(--border);
      position: sticky;
      top: 0;
      height: 100vh;
      overflow-y: auto;
      padding: 14px 14px 48px;
      font-size: 13px;
    }
    aside.sidebar.collapsed { display: none; }
    .mobile-only { display: none; }
    .side-backdrop { display: none; }
    @media (max-width: 900px) {
      aside.sidebar {
        position: fixed;
        z-index: 30;
        left: 0;
        top: 0;
        width: min(312px, 86vw);
        height: 100svh;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.25);
      }
      .mobile-only { display: inline-flex; }
      .mobile-hide { display: none; }
      .side-backdrop.is-open {
        display: block;
        position: fixed;
        inset: 0;
        z-index: 25;
        background: rgba(0, 0, 0, 0.45);
      }
    }

    .side-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 10px;
      padding-bottom: 8px;
      border-bottom: 1px solid var(--border);
    }
    .side-brand { font-weight: 700; font-size: 14px; color: var(--fg); text-decoration: none; }
    .side-sub { font-size: 11px; color: var(--muted); }
    .side-controls { margin-bottom: 10px; }
    .side-filter {
      width: 100%;
      padding: 6px 9px;
      font-size: 12.5px;
      border: 1px solid var(--border);
      border-radius: 6px;
      background: var(--bg);
      color: var(--fg);
    }
    .side-group {
      margin: 14px 0 6px;
      font-weight: 600;
      font-size: 12px;
      color: var(--muted);
    }
    .side-group a { color: var(--muted); text-decoration: none; }
    .side-group a:hover { color: var(--accent); text-decoration: underline; }
    .side-link {
      display: flex;
      gap: 6px;
      align-items: baseline;
      padding: 3px 6px;
      border-radius: 5px;
      text-decoration: none;
      color: var(--fg);
      line-height: 1.35;
    }
    .side-link:hover { background: var(--hover); }
    .side-link.active { background: var(--active-bg); color: var(--active-fg); font-weight: 600; }
    .side-group.hidden, .side-link.hidden { display: none; }
    .export-popover.is-open { display: block; }

    main.content-wrap { flex: 1; min-width: 0; }

    .topbar {
      position: sticky;
      top: 0;
      z-index: 15;
      background: var(--topbar-bg);
      backdrop-filter: blur(6px);
      border-bottom: 1px solid var(--border);
      padding: 8px 20px;
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 13px;
    }
    .topbar-actions {
      margin-left: auto;
      display: flex;
      align-items: center;
      gap: 8px;
      flex-shrink: 0;
    }
    .pill-btn {
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--fg);
      border-radius: 6px;
      padding: 5px 10px;
      font-size: 12.5px;
      font-weight: 500;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      text-decoration: none;
    }
    .pill-btn:hover { background: var(--hover); }
    .pill-btn:focus-visible, .side-link:focus-visible, .side-filter:focus-visible, .table-wrapper:focus-visible {
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }

    /* Theme button text switching purely via CSS matching OS vs meta override */
    .show-when-dark { display: none; }
    .show-when-light { display: inline; }
    @media (prefers-color-scheme: dark) {
      :root:not(:has(> head > meta[name="color-scheme"][content="light"])) .show-when-light { display: none; }
      :root:not(:has(> head > meta[name="color-scheme"][content="light"])) .show-when-dark { display: inline; }
    }
    :root:has(> head > meta[name="color-scheme"][content="dark"]) .show-when-light { display: none; }
    :root:has(> head > meta[name="color-scheme"][content="dark"]) .show-when-dark { display: inline; }

    .crumb { color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .crumb a { color: var(--accent); text-decoration: none; }
    .crumb a:hover { text-decoration: underline; }

    /* Popover Export Menu */
    [popover] {
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--fg);
      border-radius: 10px;
      padding: 14px;
      width: min(350px, calc(100vw - 24px));
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.22);
      inset: auto;
      top: 50px;
      right: 16px;
      margin: 0;
    }
    [popover]:is(:popover-open, .\:popover-open) { display: block; }
    @supports not selector(:popover-open) {
      [popover]:not(.\:popover-open) { display: none; }
    }
    .export-popover h3 { margin: 0 0 10px; font-size: 14px; }
    .export-stack { display: flex; flex-direction: column; gap: 10px; font-size: 13px; }
    .export-primary {
      width: 100%;
      justify-content: center;
      padding: 7px 12px;
      background: var(--bg-side);
      font-weight: 600;
    }
    .export-field { display: flex; flex-direction: column; gap: 5px; }
    .export-field label { font-size: 12px; font-weight: 600; color: var(--muted); }
    .export-select {
      width: 100%;
      padding: 6px 8px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--fg);
      font-size: 12.5px;
    }
    .export-check { display: flex; align-items: center; gap: 6px; font-size: 12.5px; cursor: pointer; }
    .export-status { font-size: 12px; color: var(--muted); min-height: 1.2em; }
    .export-hint { margin: 2px 0 0; font-size: 11.5px; color: var(--muted); line-height: 1.4; }
    .export-divider { height: 1px; background: var(--border); margin: 2px 0; }

    /* Reader grid: centered content + sticky On-This-Page TOC on wide viewports */
    .reader-shell {
      display: flex;
      justify-content: center;
      align-items: flex-start;
      gap: 28px;
      padding: 0 20px;
    }
    .toc-rail {
      display: none;
      width: 240px;
      flex: 0 0 240px;
      position: sticky;
      top: 64px;
      max-height: calc(100vh - 84px);
      overflow-y: auto;
      padding: 12px 0 24px 12px;
      border-left: 1px solid var(--border);
      font-size: 12.5px;
    }
    @media (min-width: 1280px) {
      .toc-rail.has-items { display: block; }
    }
    .toc-rail-title {
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      margin: 0 0 8px;
    }
    #toc-nav { scroll-target-group: auto; display: flex; flex-direction: column; gap: 3px; }
    .toc-link {
      display: block;
      padding: 3px 6px;
      border-radius: 4px;
      color: var(--muted);
      text-decoration: none;
      line-height: 1.35;
      border-left: 2px solid transparent;
    }
    .toc-link.toc-h3 { padding-left: 16px; font-size: 12px; }
    .toc-link:hover { color: var(--fg); background: var(--hover); }
    .toc-link:is(:target-current, .target-current) {
      color: var(--accent);
      border-left-color: var(--accent);
      font-weight: 600;
    }
    .toc-mobile { margin: 12px 0 18px; }
    @media (min-width: 1280px) { .toc-mobile { display: none; } }
    .toc-mobile ul { margin: 6px 0 2px; padding-left: 1.2em; font-size: 13.5px; }

    /* Markdown Typography */
    .markdown-body { flex: 1; min-width: 0; max-width: 960px; margin: 0 auto; padding: 28px 16px 80px; font-size: 16px; word-wrap: break-word; }
    @media (max-width: 640px) { .reader-shell { padding: 0 10px; } .markdown-body { padding: 20px 8px 60px; font-size: 15px; } }
    .markdown-body > p,
    .markdown-body > ul,
    .markdown-body > ol,
    .markdown-body > blockquote,
    .markdown-body > .alert { max-width: 72ch; }
    .reading-meta-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      margin: -6px 0 14px;
      padding: 2px 9px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--bg-side);
      color: var(--muted);
      font-size: 12px;
      font-weight: 500;
    }
    .markdown-body h1, .markdown-body h2, .markdown-body h3, .markdown-body h4 {
      margin-top: 24px; margin-bottom: 12px; font-weight: 600; line-height: 1.25;
    }
    .markdown-body h1 { font-size: 1.9em; padding-bottom: 0.3em; border-bottom: 1px solid var(--border); }
    .markdown-body h2 { font-size: 1.45em; padding-bottom: 0.25em; border-bottom: 1px solid var(--border); }
    .markdown-body h3 { font-size: 1.2em; }
    .markdown-body h4 { font-size: 1em; }
    .markdown-body p, .markdown-body ul, .markdown-body ol, .markdown-body blockquote, .markdown-body details {
      margin-top: 0; margin-bottom: 16px;
    }
    .markdown-body ul, .markdown-body ol { padding-left: 1.8em; }
    .markdown-body li + li { margin-top: 4px; }
    .markdown-body a { color: var(--accent); text-decoration: none; }
    .markdown-body a:hover { text-decoration: underline; }
    .markdown-body hr { height: 1px; border: 0; background: var(--border); margin: 24px 0; }
    .markdown-body blockquote {
      margin-left: 0;
      padding: 0 1em;
      color: var(--blockquote-fg);
      border-left: 4px solid var(--border);
    }
    .markdown-body code {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 85%;
      background: var(--bg-code);
      padding: 0.18em 0.38em;
      border-radius: 5px;
    }
    .markdown-body pre {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 86%;
      line-height: 1.5;
      background: var(--bg-code);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 14px 16px;
      overflow-x: auto;
      margin: 0 0 16px;
    }
    .code-wrap { position: relative; margin: 0 0 16px; max-width: 100%; }
    .code-wrap > pre { margin: 0; padding-top: 34px; }
    .copy-code-btn {
      position: absolute;
      top: 7px;
      right: 8px;
      z-index: 2;
      padding: 3px 9px;
      font-size: 11.5px;
      font-weight: 600;
      border: 1px solid var(--border);
      border-radius: 5px;
      background: var(--bg);
      color: var(--muted);
      cursor: pointer;
    }
    .copy-code-btn:hover { color: var(--fg); background: var(--hover); }
    .markdown-body pre > code { background: transparent; padding: 0; font-size: 100%; }
    .markdown-body details {
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 14px;
      background: var(--bg-side);
    }
    .markdown-body details > summary { cursor: pointer; font-weight: 600; }
    .markdown-body details[open] > summary { margin-bottom: 10px; }
    .markdown-body img { max-width: 100%; height: auto; }
    .markdown-body .task-list-item { list-style: none; margin-left: -1.3em; }

    /* Responsive Accessible Tables (page-level vertical flow, horizontal wrap inside wide tables) */
    .table-wrapper {
      overflow-x: auto;
      overflow-y: visible;
      max-inline-size: 100%;
      container-type: inline-size;
      margin: 16px 0;
      border: 1px solid var(--border);
      border-radius: 8px;
    }
    .table-wrapper > table {
      width: 100%;
      border-collapse: separate;
      border-spacing: 0;
      font-size: 13.5px;
      margin: 0;
    }
    .table-wrapper thead th {
      background: var(--bg-side);
      font-weight: 600;
      text-align: left;
    }
    .table-wrapper th, .table-wrapper td {
      padding: 7px 11px;
      border-bottom: 1px solid var(--border);
      border-right: 1px solid var(--border);
      vertical-align: top;
    }
    .table-wrapper th:last-child, .table-wrapper td:last-child { border-right: 0; }
    .table-wrapper tbody tr:last-child td { border-bottom: 0; }
    .table-wrapper tbody tr:nth-child(even) { background: var(--tr-alt); }

    .diagram-figure {
      margin: 16px 0;
      padding: 0;
      break-inside: avoid;
      page-break-inside: avoid;
    }
    .diagram-figure > pre.mermaid { margin-bottom: 8px; position: relative; }
    .diagram-figure > figcaption, .diagram-figure > p { max-width: 72ch; margin-bottom: 12px; }
    .markdown-body pre.mermaid {
      background: var(--mermaid-bg);
      text-align: center;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 14px;
      overflow-x: auto;
      position: relative;
      cursor: zoom-in;
    }
    .markdown-body pre.mermaid svg { max-width: 100%; height: auto; }
    .mermaid-zoom-hint {
      position: absolute;
      top: 8px;
      right: 8px;
      padding: 2px 8px;
      font-size: 11px;
      font-weight: 600;
      border: 1px solid var(--border);
      border-radius: 5px;
      background: var(--bg);
      color: var(--muted);
      cursor: pointer;
    }

    dialog.asp-dialog {
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 0;
      background: var(--bg);
      color: var(--fg);
      max-width: min(92vw, 1040px);
      width: min(92vw, 760px);
      max-height: 88vh;
      box-shadow: 0 20px 48px rgba(0, 0, 0, 0.35);
    }
    dialog.asp-dialog.mermaid-lightbox { width: min(94vw, 1180px); }
    dialog.asp-dialog::backdrop {
      background: rgba(0, 0, 0, 0.55);
      backdrop-filter: blur(2px);
    }
    .dialog-head {
      display: flex;
      align-items: center;
      gap: 8px;
      justify-content: space-between;
      padding: 12px 16px;
      border-bottom: 1px solid var(--border);
      background: var(--bg-side);
    }
    .dialog-head h3 { margin: 0; font-size: 14.5px; }
    .dialog-actions { display: flex; align-items: center; gap: 6px; }
    .dialog-body { padding: 14px 16px; overflow: auto; max-height: calc(88vh - 56px); }
    .search-input {
      width: 100%;
      padding: 9px 12px;
      font-size: 14px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--bg);
      color: var(--fg);
      margin-bottom: 10px;
    }
    .search-results { display: flex; flex-direction: column; gap: 8px; }
    .search-hit {
      display: block;
      padding: 9px 11px;
      border: 1px solid var(--border);
      border-radius: 8px;
      text-decoration: none;
      color: var(--fg);
      background: var(--bg);
    }
    .search-hit:hover { background: var(--hover); border-color: var(--accent); }
    .search-hit-title { font-weight: 600; font-size: 13.5px; color: var(--accent); }
    .search-hit-path { font-size: 11.5px; color: var(--muted); }
    .search-hit-snip { font-size: 12.5px; color: var(--fg); margin-top: 3px; line-height: 1.45; }
    .search-hit-snip mark { background: var(--warn-bg); color: var(--fg); border-radius: 3px; padding: 0 2px; }
    .lightbox-stage {
      overflow: auto;
      display: flex;
      justify-content: center;
      align-items: flex-start;
      min-height: 260px;
      background: var(--mermaid-bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 16px;
    }
    .lightbox-stage svg { transform-origin: top center; transition: transform 0.12s ease; max-width: none !important; }

    .alert { border-left: 4px solid; padding: 10px 16px; margin: 16px 0; border-radius: 6px; }
    .alert-title { font-weight: 600; margin-bottom: 4px; display: flex; align-items: center; gap: 6px; }
    .alert-note { border-color: var(--note-bd); background: var(--note-bg); }
    .alert-note > .alert-title::before { content: "ℹ️"; }
    .alert-tip { border-color: var(--tip-bd); background: var(--tip-bg); }
    .alert-tip > .alert-title::before { content: "💡"; }
    .alert-important { border-color: var(--imp-bd); background: var(--imp-bg); }
    .alert-important > .alert-title::before { content: "❗"; }
    .alert-warning { border-color: var(--warn-bd); background: var(--warn-bg); }
    .alert-warning > .alert-title::before { content: "⚠️"; }
    .alert-caution { border-color: var(--caut-bd); background: var(--caut-bg); }
    .alert-caution > .alert-title::before { content: "🚨"; }

    pre.code-view {
      background: var(--bg-code);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 16px;
      overflow: auto;
      font-size: 13px;
      line-height: 1.5;
    }

    /* Section PDF bundle (hidden on screen, rendered offscreen for vector SVG layout, shown during print) */
    #print-bundle { display: none; }
    #print-bundle.render-offscreen {
      display: block !important;
      position: fixed !important;
      left: -99999px !important;
      top: 0 !important;
      width: 900px !important;
      visibility: hidden !important;
      pointer-events: none !important;
    }
    .print-cover { padding-bottom: 24px; border-bottom: 2px solid #d0d7de; margin-bottom: 24px; }
    .print-cover-kicker { font-size: 13px; font-weight: 600; color: #57606a; text-transform: uppercase; letter-spacing: 0.04em; }
    .print-chapter { break-before: page; page-break-before: always; }

    @media print {
      @page { margin: 14mm 15mm; }
      :root, body {
        color-scheme: light !important;
        --bg: #ffffff !important;
        --bg-side: #f6f8fa !important;
        --bg-code: #f6f8fa !important;
        --fg: #1f2328 !important;
        --muted: #57606a !important;
        --border: #d0d7de !important;
        --accent: #0969da !important;
        --tr-alt: #f6f8fa !important;
        --mermaid-bg: #ffffff !important;
        --note-bg: #ddf4ff !important; --note-bd: #0969da !important;
        --tip-bg: #dafbe1 !important; --tip-bd: #1a7f37 !important;
        --imp-bg: #fbefff !important; --imp-bd: #8250df !important;
        --warn-bg: #fff8c5 !important; --warn-bd: #9a6700 !important;
        --caut-bg: #ffebe9 !important; --caut-bd: #cf222e !important;
        background: #ffffff !important;
        color: #1f2328 !important;
      }
      .sidebar, .topbar, .toc-rail, .toc-mobile, .side-backdrop, .reading-meta-pill, [popover], dialog, .no-print, .doc-nav-footer { display: none !important; }
      .layout, .reader-shell { display: block !important; padding: 0 !important; }
      .markdown-body { max-width: none !important; padding: 0 !important; font-size: 11pt; }
      .markdown-body > p, .markdown-body > ul, .markdown-body > ol, .markdown-body > blockquote, .markdown-body > .alert { max-width: none !important; }
      .markdown-body details { background: #ffffff !important; border-color: #d0d7de !important; }
      .table-wrapper { overflow: visible !important; max-block-size: none !important; container-type: normal !important; border: 1px solid #d0d7de !important; }
      .table-wrapper > table { width: 100% !important; table-layout: fixed; font-size: 8.5pt; }
      .table-wrapper th, .table-wrapper td { overflow-wrap: anywhere; word-break: break-word; padding: 4px 6px; }
      .table-wrapper thead th { position: static !important; }
      .diagram-figure, pre.mermaid, .alert, blockquote, pre, tr { break-inside: avoid; page-break-inside: avoid; }
      h1, h2, h3, h4 { break-after: avoid; page-break-after: avoid; }
      pre.mermaid svg { max-width: 100% !important; height: auto !important; }
      body.printing-bundle .layout { display: none !important; }
      body.printing-bundle #print-bundle { display: block !important; }
    }
  </style>
</head>
<body>
<div class="layout">
  <div id="side-backdrop" class="side-backdrop" aria-hidden="true"></div>
  <aside class="sidebar" id="sidebar" aria-label="Primer navigation">
    <div class="side-header">
      <div>
        <a class="side-brand" href="#/README.md">🛡️ AI Security Primer</a>
        <div class="side-sub" id="side-progress">Web Reader</div>
      </div>
      <button class="pill-btn mobile-only" id="close-side" type="button" aria-label="Close navigation menu">✕</button>
    </div>
    <div class="side-controls">
      <input class="side-filter" id="side-filter" type="search" placeholder="Filter titles, IDs, CVE or terms..." aria-label="Filter chapters and full text">
    </div>
    <nav id="sidebar-nav" aria-label="Curriculum chapters"></nav>
  </aside>
  <main class="content-wrap">
    <div class="topbar">
      <button class="pill-btn" id="toggle-side" type="button" aria-expanded="true" aria-controls="sidebar">☰ Menu</button>
      <div class="crumb" id="crumb"><a href="#/README.md">Home</a></div>
      <div class="topbar-actions">
        <button class="pill-btn" id="search-btn" type="button" aria-label="Full-text search">🔍 Search <span class="mobile-hide" style="opacity:.65;font-size:11px">⌘K</span></button>
        <button class="pill-btn" id="theme-toggle" type="button" aria-label="Toggle color theme">
          <span class="show-when-light">🌙 Dark</span>
          <span class="show-when-dark">☀️ Light</span>
        </button>
        <button class="pill-btn" id="export-btn" type="button" commandfor="export-menu" command="toggle-popover">🖨️ Export PDF ▾</button>
        <a class="pill-btn" id="github-link" href="__REPO_URL__" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
      </div>
    </div>
    <div class="reader-shell">
      <article class="markdown-body" id="content">
        <p>Loading The AI Security Primer…</p>
      </article>
      <aside class="toc-rail" id="toc-rail" aria-label="On this page">
        <div class="toc-rail-title">On this page</div>
        <nav id="toc-nav"></nav>
      </aside>
    </div>
  </main>
</div>

<dialog id="search-dialog" class="asp-dialog" closedby="any" aria-labelledby="search-dialog-title">
  <div class="dialog-head">
    <h3 id="search-dialog-title">🔍 Search The AI Security Primer</h3>
    <button type="button" class="pill-btn" id="search-close" aria-label="Close search dialog">✕ Close</button>
  </div>
  <div class="dialog-body">
    <input type="search" id="search-input" class="search-input" placeholder="Search concepts, RFC 8707, CVE-2025-32711, cache_salt, K18..." aria-label="Search full documentation">
    <div id="search-meta" class="export-status" aria-live="polite"></div>
    <div id="search-results" class="search-results"></div>
  </div>
</dialog>

<dialog id="mermaid-lightbox" class="asp-dialog mermaid-lightbox" closedby="any" aria-labelledby="lightbox-title">
  <div class="dialog-head">
    <h3 id="lightbox-title">Diagram preview</h3>
    <div class="dialog-actions">
      <button type="button" class="pill-btn" id="zoom-out" aria-label="Zoom out">−</button>
      <button type="button" class="pill-btn" id="zoom-reset">100%</button>
      <button type="button" class="pill-btn" id="zoom-in" aria-label="Zoom in">+</button>
      <button type="button" class="pill-btn" id="lightbox-close" aria-label="Close diagram preview">✕ Close</button>
    </div>
  </div>
  <div class="dialog-body">
    <div class="lightbox-stage" id="lightbox-stage"></div>
  </div>
</dialog>

<div id="export-menu" popover class="export-popover" role="region" aria-label="Export PDF options">
  <h3>Export as Vector PDF</h3>
  <div class="export-stack">
    <button type="button" class="pill-btn export-primary" id="export-page-btn">📄 Export current page as PDF</button>
    <div class="export-divider"></div>
    <div class="export-field">
      <label for="export-section-select">Section / Part</label>
      <select id="export-section-select" class="export-select"></select>
    </div>
    <button type="button" class="pill-btn export-primary" id="export-section-btn">📚 Export selected section as PDF</button>
    <label class="export-check">
      <input type="checkbox" id="pdf-expand-details" checked>
      Expand collapsible answers &amp; tables
    </label>
    <div id="export-status" class="export-status" aria-live="polite"></div>
    <p class="export-hint">Opens your browser's Print → Save as PDF dialog for crisp vector Mermaid diagrams and searchable text.</p>
  </div>
</div>

<div id="print-bundle" class="print-bundle markdown-body" aria-hidden="true"></div>

<script src="https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js"
        integrity="sha384-/TQbtLCAerC3jgaim+N78RZSDYV7ryeoBCVqTuzRrFec2akfBkHS7ACQ3PQhvMVi"
        crossorigin="anonymous"></script>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.21/dist/katex.min.js"
        integrity="sha384-Rma6DA2IPUwhNxmrB/7S3Tno0YY7sFu9WSYMCuulLhIqYSGZ2gKCJWIqhBWqMQfh"
        crossorigin="anonymous"></script>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11.17.2/dist/mermaid.min.js"
        integrity="sha384-EOXBFmc3gx5mb+vn0vPvvGqACToJD24hhacX5Yx+8NUUQrHIle/Qi5Bg9o3zKwW2"
        crossorigin="anonymous"></script>
<script>
  (() => {
    const SAFE_TAGS = [
      "h1", "h2", "h3", "h4", "h5", "h6", "p", "br", "hr", "a",
      "strong", "em", "b", "i", "del", "s", "code", "pre", "blockquote",
      "ul", "ol", "li", "table", "thead", "tbody", "tr", "th", "td",
      "details", "summary", "div", "span", "img", "input", "sup", "sub",
      "kbd", "dl", "dt", "dd"
    ];
    const SAFE_ATTRS = [
      "href", "title", "alt", "src", "class", "id", "open",
      "type", "checked", "disabled", "colspan", "rowspan", "align"
    ];
    const CODE_EXTENSIONS = new Set([".py", ".json", ".jsonc", ".txt", ".yml", ".yaml", ".toml", ".cff", ".sh", ".mmd"]);
    const CODE_FILENAMES = new Set(["LICENSE", "LICENSE-CODE"]);
    const NAV_BLOCK_RE = /\n?---\s*\n<!-- BEGIN:NAV -->[\s\S]*?<!-- END:NAV -->\s*$/;
    const BACK_FOOTER_RE = /\n?---\s*\n\[(?:⬅ Back to |🏠 Home\])[^\n]+\s*$/;

    const metaScheme = document.querySelector('meta[name="color-scheme"]');
    const osDarkQuery = window.matchMedia("(prefers-color-scheme: dark)");

    let domPurifyPromise = null;
    function loadDOMPurify() {
      if (window.DOMPurify) return Promise.resolve(window.DOMPurify);
      if (domPurifyPromise) return domPurifyPromise;
      domPurifyPromise = new Promise((resolve, reject) => {
        const s = document.createElement("script");
        s.src = "https://cdn.jsdelivr.net/npm/dompurify@3.2.4/dist/purify.min.js";
        s.integrity = "sha384-eEu5CTj3qGvu9PdJuS+YlkNi7d2XxQROAFYOr59zgObtlcux1ae1Il3u7jvdCSWu";
        s.crossOrigin = "anonymous";
        s.onload = () => resolve(window.DOMPurify);
        s.onerror = () => reject(new Error("Failed to load DOMPurify"));
        document.head.appendChild(s);
      });
      return domPurifyPromise;
    }

    async function safeSetHTML(el, htmlStr) {
      if ("setHTML" in Element.prototype) {
        try {
          el.setHTML(htmlStr, { sanitizer: { elements: SAFE_TAGS, attributes: SAFE_ATTRS } });
          return;
        } catch (_) {
          /* Fall back to DOMPurify when browser setHTML expects native Sanitizer instances */
        }
      }
      const purify = await loadDOMPurify();
      el.innerHTML = purify.sanitize(htmlStr, {
        ALLOWED_TAGS: [...SAFE_TAGS, "#text"],
        ALLOWED_ATTR: SAFE_ATTRS,
        ALLOW_ARIA_ATTR: false,
        ALLOW_DATA_ATTR: false,
        KEEP_CONTENT: false,
        ALLOW_UNKNOWN_PROTOCOLS: false
      });
    }

    function resolvedScheme() {
      const m = metaScheme.content;
      if (m === "dark" || m === "light") return m;
      return osDarkQuery.matches ? "dark" : "light";
    }

    function mermaidThemeName() {
      return resolvedScheme() === "dark" ? "dark" : "default";
    }

    let manifest = null;
    let dirsWithReadme = new Set();
    let pageSectionMap = new Map();
    let currentRelPath = "README.md";
    let currentAnchor = "";
    let printCleanup = null;

    function statusIcon(status, customBadge) {
      if (customBadge) return customBadge;
      if (status === "reviewed") return "✅";
      if (status === "draft") return "✍️";
      return "🚧";
    }

    function buildSidebar(data) {
      const nav = document.getElementById("sidebar-nav");
      nav.textContent = "";
      const prog = document.getElementById("side-progress");
      if (data.progress) {
        prog.textContent = `${data.progress.reviewed}/${data.progress.total} reviewed · ${data.progress.labsReady} labs`;
      }

      const mkLink = (path, label, icon, secKey = "") => {
        const a = document.createElement("a");
        a.className = "side-link";
        a.dataset.path = path;
        if (secKey) a.dataset.secKey = secKey;
        a.href = `#/${path}`;
        const ic = document.createElement("span");
        ic.textContent = icon;
        const tx = document.createElement("span");
        tx.textContent = label;
        a.append(ic, tx);
        return a;
      };

      nav.appendChild(mkLink("README.md", "Home (Master Hub)", "🏠", "home"));

      for (const sec of data.sections) {
        const grp = document.createElement("div");
        grp.className = "side-group";
        grp.dataset.secKey = sec.key;
        const ga = document.createElement("a");
        ga.href = `#/${sec.indexPath}`;
        ga.textContent = `${sec.emoji} ${sec.title}`;
        grp.appendChild(ga);
        nav.appendChild(grp);
        pageSectionMap.set(sec.indexPath, sec.key);
        for (const p of sec.pages) {
          pageSectionMap.set(p.path, sec.key);
          nav.appendChild(mkLink(p.path, `${p.id} · ${p.title}`, statusIcon(p.status, p.badge), sec.key));
        }
      }

      const sel = document.getElementById("export-section-select");
      sel.textContent = "";
      for (const sec of data.sections) {
        const opt = document.createElement("option");
        opt.value = sec.key;
        opt.textContent = `${sec.emoji} ${sec.title} (${sec.pages.length})`;
        sel.appendChild(opt);
      }
    }

    function highlightSidebar(path) {
      let active = null;
      document.querySelectorAll(".side-link").forEach(a => {
        const match = a.dataset.path === path;
        a.classList.toggle("active", match);
        if (match) active = a;
      });
      if (!active && path.startsWith("labs/L")) {
        const labPrefix = path.split("/").slice(0, 2).join("/") + "/README.md";
        document.querySelectorAll(".side-link").forEach(a => {
          const match = a.dataset.path === labPrefix;
          a.classList.toggle("active", match);
          if (match) active = a;
        });
      }
      if (active) active.scrollIntoView({ block: "nearest" });

      const sel = document.getElementById("export-section-select");
      const secKey = pageSectionMap.get(path);
      if (secKey && sel.value !== secKey) sel.value = secKey;
    }

    function normalizeRelative(relTarget, fromFile) {
      const cleanFrom = fromFile.replace(/^\/+/, "");
      const u = new URL(relTarget, `https://primer.local/${cleanFrom}`);
      let path = u.pathname.replace(/^\/+/, "");
      const noSlash = path.replace(/\/+$/, "");
      if (path.endsWith("/") && dirsWithReadme.has(noSlash)) {
        path = noSlash ? `${noSlash}/README.md` : "README.md";
      } else if (!path.split("/").pop().includes(".") && dirsWithReadme.has(noSlash)) {
        path = `${noSlash}/README.md`;
      }
      return {
        path: decodeURIComponent(path || "README.md"),
        hash: u.hash ? decodeURIComponent(u.hash.slice(1)) : ""
      };
    }

    function extractTitle(mdText, fallback) {
      const m = mdText.match(/^#\s+(.+)$/m);
      return m ? m[1].trim() : fallback;
    }

    function updateBreadcrumb(relPath) {
      const crumb = document.getElementById("crumb");
      crumb.textContent = "";
      const home = document.createElement("a");
      home.href = "#/README.md";
      home.textContent = "Home";
      crumb.appendChild(home);
      if (relPath && relPath !== "README.md") {
        const parts = relPath.split("/");
        let acc = "";
        parts.forEach((seg, idx) => {
          crumb.appendChild(document.createTextNode(" / "));
          acc = acc ? `${acc}/${seg}` : seg;
          if (idx < parts.length - 1 && dirsWithReadme.has(acc)) {
            const a = document.createElement("a");
            a.href = `#/${acc}/README.md`;
            a.textContent = seg;
            crumb.appendChild(a);
          } else {
            crumb.appendChild(document.createTextNode(seg));
          }
        });
      }
    }

    let searchIndex = null;
    let tocObserver = null;
    const mobileQuery = window.matchMedia("(max-width: 900px)");

    function mermaidInitConfig(themeName) {
      const cfg = {
        startOnLoad: false,
        theme: themeName,
        securityLevel: "strict",
        flowchart: { htmlLabels: true }
      };
      if (themeName === "dark") {
        cfg.themeVariables = {
          darkMode: true,
          background: "#161b22",
          primaryColor: "#21262d",
          primaryTextColor: "#f0f6fc",
          primaryBorderColor: "#58a6ff",
          lineColor: "#9aa4b2",
          secondaryColor: "#1f242c",
          tertiaryColor: "#27153a",
          textColor: "#f0f6fc",
          edgeLabelBackground: "#161b22",
          clusterBkg: "#1c2128",
          clusterBorder: "#6e7681",
          actorBkg: "#21262d",
          actorBorder: "#58a6ff",
          actorTextColor: "#f0f6fc",
          signalColor: "#c9d1d9",
          signalTextColor: "#f0f6fc",
          noteBkgColor: "#27153a",
          noteTextColor: "#f0f6fc",
          noteBorderColor: "#a371f7"
        };
      }
      return cfg;
    }

    async function renderMermaidsIn(container, themeName, includeCollapsed = false) {
      if (!window.mermaid) return;
      const nodes = Array.from(container.querySelectorAll("pre.mermaid")).filter(n =>
        includeCollapsed ? true : !n.closest("details:not([open])")
      );
      if (nodes.length === 0) return;
      for (const n of nodes) {
        if (!n.dataset.mermaidSrc) n.dataset.mermaidSrc = n.textContent;
        n.textContent = n.dataset.mermaidSrc;
        n.removeAttribute("data-processed");
      }
      mermaid.initialize(mermaidInitConfig(themeName));
      await mermaid.run({ nodes });
      nodes.forEach(n => attachMermaidLightbox(n));
    }

    function openMermaidLightbox(preEl) {
      const svg = preEl.querySelector("svg");
      if (!svg) return;
      const dlg = document.getElementById("mermaid-lightbox");
      const stage = document.getElementById("lightbox-stage");
      stage.textContent = "";
      const cloned = svg.cloneNode(true);
      cloned.style.transform = "scale(1)";
      stage.dataset.zoom = "1";
      stage.appendChild(cloned);
      document.getElementById("zoom-reset").textContent = "100%";
      if (typeof dlg.showModal === "function") dlg.showModal();
    }

    function attachMermaidLightbox(preEl) {
      if (preEl.dataset.zoomWired) return;
      preEl.dataset.zoomWired = "1";
      preEl.title = "Click diagram to inspect and zoom";
      const hint = document.createElement("button");
      hint.type = "button";
      hint.className = "mermaid-zoom-hint no-print";
      hint.textContent = "⤢ Zoom";
      hint.setAttribute("aria-label", "Expand diagram in zoomable preview");
      hint.addEventListener("click", (e) => {
        e.stopPropagation();
        openMermaidLightbox(preEl);
      });
      preEl.appendChild(hint);
      preEl.addEventListener("click", () => openMermaidLightbox(preEl));
    }

    async function renderMarkdownInto(container, mdText, relPath, opts = {}) {
      const expandDetails = Boolean(opts.expandDetails);
      const forceLightMermaid = Boolean(opts.forceLightMermaid);
      const idPrefix = opts.idPrefix || "";
      const sourceMd = opts.stripNav ? mdText.replace(NAV_BLOCK_RE, "").replace(BACK_FOOTER_RE, "") : mdText;

      const mathTokens = [];
      const tokRx = /(^```[\s\S]*?^```|`[^`\n]+`|\$\$([\s\S]+?)\$\$|\$(?!\s)([^$\n]*?\S)\$(?![0-9A-Za-z]))/gm;
      const shielded = sourceMd.replace(tokRx, (full, _g1, disp, inl) => {
        if (disp !== undefined) {
          const id = `@@ASP_MATH_${mathTokens.length}@@`;
          mathTokens.push({ expr: disp.trim(), displayMode: true });
          return id;
        }
        if (inl !== undefined) {
          const id = `@@ASP_MATH_${mathTokens.length}@@`;
          mathTokens.push({ expr: inl, displayMode: false });
          return id;
        }
        return full;
      });

      if (!window.marked || typeof window.marked.parse !== "function") {
        container.textContent = "";
        const warn = document.createElement("div");
        warn.className = "alert alert-warning";
        const wt = document.createElement("div");
        wt.className = "alert-title";
        wt.textContent = "Offline fallback";
        const wp = document.createElement("p");
        wp.textContent = "Markdown renderer library (marked via cdn.jsdelivr.net) could not be loaded. Displaying plain Markdown text below.";
        warn.append(wt, wp);
        const pre = document.createElement("pre");
        pre.className = "code-view";
        pre.textContent = mdText;
        container.append(warn, pre);
        return;
      }

      const rawHtml = marked.parse(shielded, { gfm: true });
      await safeSetHTML(container, rawHtml);

      // Assign GitHub-compatible heading IDs BEFORE KaTeX injects hidden .katex-mathml duplicates.
      const restoreMathText = raw => raw.replace(/@@ASP_MATH_(\d+)@@/g, (_m, i) => (mathTokens[Number(i)] || {}).expr || "");
      const slug = t => t.trim().toLowerCase().replace(/[^\p{L}\p{N}\s_-]/gu, "").replace(/\s/g, "-");
      const slugCounts = {};
      if (idPrefix) {
        container.querySelectorAll("[id]").forEach(el => {
          if (!/^H[1-6]$/.test(el.tagName)) el.id = `${idPrefix}-${el.id}`;
        });
      }
      container.querySelectorAll("h1, h2, h3, h4, h5, h6").forEach(h => {
        const base = slug(restoreMathText(h.textContent));
        slugCounts[base] = (slugCounts[base] || 0) + 1;
        const ghSlug = slugCounts[base] > 1 ? `${base}-${slugCounts[base] - 1}` : base;
        h.id = idPrefix ? `${idPrefix}-${ghSlug}` : ghSlug;
        h.setAttribute("tabindex", "-1");
      });

      if (mathTokens.length > 0 && window.katex) {
        const walker = document.createTreeWalker(container, NodeFilter.SHOW_TEXT);
        const textNodes = [];
        let node;
        while ((node = walker.nextNode())) {
          if (node.nodeValue && node.nodeValue.includes("@@ASP_MATH_") && !node.parentElement.closest("code, pre")) {
            textNodes.push(node);
          }
        }
        const phRx = /@@ASP_MATH_(\d+)@@/g;
        for (const tn of textNodes) {
          const val = tn.nodeValue;
          let last = 0;
          let match;
          const frag = document.createDocumentFragment();
          phRx.lastIndex = 0;
          while ((match = phRx.exec(val)) !== null) {
            if (match.index > last) frag.appendChild(document.createTextNode(val.slice(last, match.index)));
            const item = mathTokens[Number(match[1])];
            const span = document.createElement(item.displayMode ? "div" : "span");
            try {
              katex.render(item.expr, span, { displayMode: item.displayMode, throwOnError: false, strict: false, trust: false });
            } catch (_) {
              span.textContent = item.expr;
            }
            frag.appendChild(span);
            last = phRx.lastIndex;
          }
          if (last < val.length) frag.appendChild(document.createTextNode(val.slice(last)));
          tn.replaceWith(frag);
        }
      }

      container.querySelectorAll("table").forEach(tbl => {
        if (tbl.parentElement && tbl.parentElement.classList.contains("table-wrapper")) return;
        const wrap = document.createElement("div");
        wrap.className = "table-wrapper";
        wrap.setAttribute("tabindex", "0");
        wrap.setAttribute("role", "region");
        wrap.setAttribute("aria-label", "Scrollable table");
        tbl.parentNode.insertBefore(wrap, tbl);
        wrap.appendChild(tbl);
      });

      container.querySelectorAll("blockquote").forEach(bq => {
        const p = bq.querySelector("p");
        if (!p) return;
        const m = p.innerHTML.match(/^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(<br\s*\/?>)?/);
        if (!m) return;
        const kind = m[1].toLowerCase();
        p.innerHTML = p.innerHTML.replace(m[0], "");
        if (!p.textContent.trim() && !p.querySelector("img, svg, code")) {
          p.remove();
        }
        const box = document.createElement("div");
        box.className = `alert alert-${kind}`;
        const title = document.createElement("div");
        title.className = "alert-title";
        title.textContent = m[1][0] + m[1].slice(1).toLowerCase();
        box.appendChild(title);
        while (bq.firstChild) box.appendChild(bq.firstChild);
        bq.replaceWith(box);
      });

      container.querySelectorAll("img[src]").forEach(img => {
        const rawSrc = img.getAttribute("src") || "";
        if (!rawSrc || /^(?:https?:|data:|blob:)/i.test(rawSrc)) return;
        const norm = normalizeRelative(rawSrc, relPath);
        img.src = `./${norm.path}`;
      });

      container.querySelectorAll("a[href]").forEach(a => {
        const rawHref = a.getAttribute("href") || "";
        if (!rawHref) return;
        if (/^(?:https?:|mailto:)/i.test(rawHref)) {
          a.target = "_blank";
          a.rel = "noopener noreferrer";
          return;
        }
        if (rawHref.startsWith("#")) {
          let anc = rawHref.slice(1);
          try { anc = decodeURIComponent(anc); } catch (_) {}
          a.href = idPrefix ? `#${idPrefix}-${anc}` : `#/${relPath}::${anc}`;
          return;
        }
        const resolved = normalizeRelative(rawHref, relPath);
        if (opts.sectionMap) {
          const entry = opts.sectionMap.get(resolved.path);
          if (entry) {
            a.href = resolved.hash ? `#${entry.prefix}-${resolved.hash}` : `#${entry.chId}`;
          } else {
            const repoBase = (manifest && manifest.repoUrl) || "__REPO_URL__";
            a.href = `${repoBase}/blob/main/${encodeURI(resolved.path)}${resolved.hash ? `#${resolved.hash}` : ""}`;
            a.target = "_blank";
            a.rel = "noopener noreferrer";
          }
          return;
        }
        a.href = resolved.hash ? `#/${resolved.path}::${resolved.hash}` : `#/${resolved.path}`;
      });

      // Mark or remove nav footer (last <hr> + <p> containing Home) for clean PDFs
      const children = Array.from(container.children);
      if (children.length >= 2) {
        const lastEl = children[children.length - 1];
        const prevEl = children[children.length - 2];
        if (prevEl.tagName === "HR" && lastEl.tagName === "P" && lastEl.textContent.includes("Home")) {
          if (opts.stripNav) {
            prevEl.remove();
            lastEl.remove();
          } else {
            prevEl.classList.add("doc-nav-footer");
            lastEl.classList.add("doc-nav-footer");
          }
        }
      }

      // Compute reading-time pill (~200 wpm excluding code blocks & nav footer)
      if (!opts.stripNav) {
        const firstH1 = container.querySelector("h1");
        if (firstH1) {
          const clone = container.cloneNode(true);
          clone.querySelectorAll("pre, .doc-nav-footer").forEach(el => el.remove());
          const words = (clone.textContent || "").trim().split(/\s+/).filter(Boolean).length;
          if (words >= 40) {
            const mins = Math.max(1, Math.round(words / 200));
            const pill = document.createElement("div");
            pill.className = "reading-meta-pill no-print";
            pill.textContent = `⏱️ ~${mins} min read · ${words.toLocaleString()} words`;
            firstH1.insertAdjacentElement("afterend", pill);
          }
        }
      }

      // Wrap Mermaid blocks (grouped with takeaway paragraph inside .diagram-figure) and add Copy buttons to code blocks
      container.querySelectorAll("pre > code").forEach(code => {
        const pre = code.parentElement;
        if (code.classList.contains("language-mermaid")) {
          const mPre = document.createElement("pre");
          mPre.className = "mermaid";
          mPre.dataset.mermaidSrc = code.textContent;
          mPre.textContent = code.textContent;
          pre.replaceWith(mPre);
          const next = mPre.nextElementSibling;
          const fig = document.createElement("figure");
          fig.className = "diagram-figure";
          mPre.parentNode.insertBefore(fig, mPre);
          fig.appendChild(mPre);
          if (next && next.tagName === "P" && !next.closest(".alert, details") && next.textContent.trim().length > 0 && next.textContent.trim().length < 480) {
            fig.appendChild(next);
          }
          return;
        }
        if (pre.closest(".code-wrap")) return;
        const wrap = document.createElement("div");
        wrap.className = "code-wrap";
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "copy-code-btn no-print";
        btn.textContent = "Copy";
        btn.setAttribute("aria-label", "Copy code snippet");
        btn.addEventListener("click", async () => {
          const text = code.textContent || "";
          try {
            await navigator.clipboard.writeText(text);
          } catch (_) {
            const ta = document.createElement("textarea");
            ta.value = text;
            ta.style.position = "fixed";
            ta.style.opacity = "0";
            document.body.appendChild(ta);
            ta.select();
            document.execCommand("copy");
            ta.remove();
          }
          btn.textContent = "Copied!";
          setTimeout(() => { btn.textContent = "Copy"; }, 1400);
        });
        pre.parentNode.insertBefore(wrap, pre);
        wrap.append(btn, pre);
      });

      if (expandDetails) {
        container.querySelectorAll("details").forEach(d => { d.open = true; });
      }

      await renderMermaidsIn(container, forceLightMermaid ? "default" : mermaidThemeName(), expandDetails);

      if (!expandDetails && window.mermaid) {
        container.querySelectorAll("details").forEach(det => {
          det.addEventListener("toggle", async () => {
            if (!det.open) return;
            const pending = Array.from(det.querySelectorAll("pre.mermaid:not([data-processed])"));
            if (pending.length > 0) {
              mermaid.initialize(mermaidInitConfig(mermaidThemeName()));
              await mermaid.run({ nodes: pending });
              pending.forEach(n => attachMermaidLightbox(n));
            }
          });
        });
      }

      if (!opts.stripNav && container.id === "content") {
        buildOnThisPageToc(container, relPath);
      }
    }

    function buildOnThisPageToc(container, relPath) {
      const tocRail = document.getElementById("toc-rail");
      const tocNav = document.getElementById("toc-nav");
      tocNav.textContent = "";
      if (tocObserver) { tocObserver.disconnect(); tocObserver = null; }
      container.querySelectorAll(".toc-mobile").forEach(el => el.remove());

      const headings = Array.from(container.querySelectorAll("h2[id], h3[id]")).filter(h => !h.closest("details"));
      if (headings.length < 3) {
        tocRail.classList.remove("has-items");
        return;
      }

      const mkTocLink = (h, isMobile = false) => {
        const a = document.createElement("a");
        a.className = `toc-link ${h.tagName === "H3" ? "toc-h3" : ""}`.trim();
        a.href = isMobile ? `#/${relPath}::${h.id}` : `#${h.id}`;
        a.dataset.targetId = h.id;
        a.textContent = h.textContent.trim();
        a.addEventListener("click", (ev) => {
          ev.preventDefault();
          const tgt = document.getElementById(h.id);
          if (tgt) tgt.scrollIntoView({ behavior: "smooth", block: "start" });
          history.replaceState(null, "", `#/${relPath}::${h.id}`);
        });
        return a;
      };

      const links = [];
      headings.forEach(h => {
        const a = mkTocLink(h, false);
        tocNav.appendChild(a);
        links.push(a);
      });
      tocRail.classList.add("has-items");

      // Inline collapsible TOC for narrow viewports (< 1280px)
      const anchorNode = container.querySelector(".reading-meta-pill") || container.querySelector("h1");
      if (anchorNode) {
        const mob = document.createElement("details");
        mob.className = "toc-mobile no-print";
        const sum = document.createElement("summary");
        sum.textContent = `On this page (${headings.length} sections)`;
        const ul = document.createElement("ul");
        headings.forEach(h => {
          const li = document.createElement("li");
          li.appendChild(mkTocLink(h, true));
          ul.appendChild(li);
        });
        mob.append(sum, ul);
        anchorNode.insertAdjacentElement("afterend", mob);
      }

      if (!CSS.supports("scroll-target-group: auto") && "IntersectionObserver" in window) {
        tocObserver = new IntersectionObserver((entries) => {
          for (const entry of entries) {
            if (!entry.isIntersecting) continue;
            const id = entry.target.id;
            links.forEach(link => {
              const active = link.dataset.targetId === id;
              link.classList.toggle("target-current", active);
              link.setAttribute("aria-current", String(active));
            });
          }
        }, { rootMargin: "-15% 0px -70% 0px", threshold: 0 });
        headings.forEach(h => tocObserver.observe(h));
      }
    }

    function parseRouteHash() {
      let h = location.hash || "";
      if (!h || h === "#" || h === "#/") return { path: "README.md", anchor: "" };
      if (!h.startsWith("#/")) {
        const anchor = h.slice(1);
        return { path: currentRelPath || "README.md", anchor };
      }
      const raw = h.slice(2);
      const sep = raw.indexOf("::");
      if (sep >= 0) {
        return {
          path: decodeURIComponent(raw.slice(0, sep)) || "README.md",
          anchor: decodeURIComponent(raw.slice(sep + 2))
        };
      }
      return { path: decodeURIComponent(raw) || "README.md", anchor: "" };
    }

    async function loadRoute() {
      const { path, anchor } = parseRouteHash();
      let targetPath = path.replace(/^\/+/, "");
      const noSlash = targetPath.replace(/\/+$/, "");
      if (dirsWithReadme.has(noSlash) && !noSlash.endsWith(".md")) {
        targetPath = noSlash ? `${noSlash}/README.md` : "README.md";
      }

      currentRelPath = targetPath;
      currentAnchor = anchor;
      updateBreadcrumb(targetPath);
      highlightSidebar(targetPath);

      const contentEl = document.getElementById("content");
      try {
        const fileName = targetPath.split("/").pop();
        const dotIdx = fileName.lastIndexOf(".");
        const ext = dotIdx >= 0 ? fileName.slice(dotIdx).toLowerCase() : "";
        const isMarkdown = ext === ".md" || ext === ".markdown";
        const isCode = CODE_EXTENSIONS.has(ext) || CODE_FILENAMES.has(fileName);
        const assetUrl = `./${encodeURI(targetPath)}`;

        if (!isMarkdown && !isCode) {
          let ok = false;
          try {
            const hr = await fetch(assetUrl, { method: "HEAD" });
            ok = hr.ok;
          } catch (_) {}
          if (!ok) {
            const gr = await fetch(assetUrl);
            if (!gr.ok) throw new Error(`HTTP ${gr.status} loading ${targetPath}`);
          }
          document.title = `${fileName} — The AI Security Primer`;
          contentEl.textContent = "";
          const h1 = document.createElement("h1");
          h1.textContent = targetPath;
          contentEl.appendChild(h1);

          if ([".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp"].includes(ext)) {
            const fig = document.createElement("figure");
            const img = document.createElement("img");
            img.src = assetUrl;
            img.alt = fileName;
            img.style.maxWidth = "100%";
            img.style.height = "auto";
            img.style.border = "1px solid var(--border)";
            img.style.borderRadius = "8px";
            img.style.padding = "8px";
            img.style.background = "#ffffff";
            fig.appendChild(img);
            contentEl.appendChild(fig);
          } else {
            const note = document.createElement("p");
            note.textContent = "Binary or non-Markdown asset preview is not rendered inline as text. Download or open it directly below.";
            contentEl.appendChild(note);
          }

          const actions = document.createElement("p");
          actions.style.display = "flex";
          actions.style.gap = "10px";
          actions.style.flexWrap = "wrap";
          const dl = document.createElement("a");
          dl.className = "pill-btn";
          dl.href = assetUrl;
          dl.setAttribute("download", fileName);
          dl.textContent = `⬇ Download ${fileName}`;
          const rawA = document.createElement("a");
          rawA.className = "pill-btn";
          rawA.href = assetUrl;
          rawA.target = "_blank";
          rawA.rel = "noopener noreferrer";
          rawA.textContent = "Open asset in new tab ↗";
          actions.append(dl, rawA);
          contentEl.appendChild(actions);
        } else {
          const resp = await fetch(assetUrl);
          if (!resp.ok) throw new Error(`HTTP ${resp.status} loading ${targetPath}`);
          const raw = await resp.text();
          if (isMarkdown) {
            const title = extractTitle(raw, fileName);
            document.title = `${title} — The AI Security Primer`;
            await renderMarkdownInto(contentEl, raw, targetPath, { expandDetails: false });
          } else {
            document.title = `${fileName} — The AI Security Primer`;
            contentEl.textContent = "";
            const h1 = document.createElement("h1");
            h1.textContent = targetPath;
            const rawLink = document.createElement("p");
            const a = document.createElement("a");
            a.href = assetUrl;
            a.target = "_blank";
            a.rel = "noopener noreferrer";
            a.textContent = "Open raw file ↗";
            rawLink.appendChild(a);
            const pre = document.createElement("pre");
            pre.className = "code-view";
            const code = document.createElement("code");
            code.textContent = raw;
            pre.appendChild(code);
            contentEl.append(h1, rawLink, pre);
          }
        }

        if (anchor) {
          const targetEl = document.getElementById(anchor);
          if (targetEl) {
            let openedAny = false;
            let p = targetEl.parentElement;
            while (p) {
              if (p.tagName === "DETAILS" && !p.open) {
                p.open = true;
                openedAny = true;
              }
              p = p.parentElement;
            }
            if (openedAny) {
              await renderMermaidsIn(contentEl, mermaidThemeName(), false);
            }
            targetEl.scrollIntoView();
          }
        } else {
          window.scrollTo(0, 0);
        }
      } catch (err) {
        contentEl.textContent = "";
        const h1 = document.createElement("h1");
        h1.textContent = "Page not found";
        const p = document.createElement("p");
        p.textContent = String(err.message || err);
        const back = document.createElement("p");
        const a = document.createElement("a");
        a.href = "#/README.md";
        a.textContent = "Return to Master Hub";
        back.appendChild(a);
        contentEl.append(h1, p, back);
      }
    }

    function hideExportPopover() {
      const pop = document.getElementById("export-menu");
      try {
        if (typeof pop.hidePopover === "function") pop.hidePopover();
        pop.classList.remove("is-open");
      } catch (_) {}
    }

    // Native fallback toggle for browsers without Invoker Commands / Popover API (no external polyfill scripts).
    if (!("commandForElement" in HTMLButtonElement.prototype) || !Object.hasOwn(HTMLElement.prototype, "popover")) {
      const btn = document.getElementById("export-btn");
      const pop = document.getElementById("export-menu");
      if (btn && pop) {
        btn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          if (typeof pop.togglePopover === "function") {
            pop.togglePopover();
          } else {
            pop.classList.toggle("is-open");
          }
        });
        document.addEventListener("click", (ev) => {
          if (!pop.contains(ev.target) && ev.target !== btn) hideExportPopover();
        });
      }
    }

    async function exportCurrentPagePdf() {
      hideExportPopover();
      const contentEl = document.getElementById("content");
      const expand = document.getElementById("pdf-expand-details").checked;
      const closedDetails = [];
      if (expand) {
        contentEl.querySelectorAll("details:not([open])").forEach(d => {
          closedDetails.push(d);
          d.open = true;
        });
      }
      const prevTheme = mermaidThemeName();
      await renderMermaidsIn(contentEl, "default", expand);

      const prevTitle = document.title;
      printCleanup = async () => {
        document.title = prevTitle;
        if (prevTheme !== "default") {
          await renderMermaidsIn(contentEl, prevTheme, true);
        }
        closedDetails.forEach(d => { d.open = false; });
        document.getElementById("export-btn").focus();
      };
      window.print();
    }

    async function exportSectionPdf(sectionKey) {
      if (!manifest) return;
      const sec = manifest.sections.find(s => s.key === sectionKey);
      if (!sec) return;
      const statusEl = document.getElementById("export-status");
      const pageBtn = document.getElementById("export-page-btn");
      const secBtn = document.getElementById("export-section-btn");
      const expand = document.getElementById("pdf-expand-details").checked;
      const bundle = document.getElementById("print-bundle");
      const prevTitle = document.title;

      pageBtn.disabled = true;
      secBtn.disabled = true;
      statusEl.textContent = `Fetching ${sec.shortTitle} (${sec.pages.length} chapters)…`;

      try {
        const items = [{ id: sec.shortTitle, title: sec.title, path: sec.indexPath, isIndex: true }];
        for (const p of sec.pages) {
          items.push({ id: p.id, title: p.title, path: p.path, isIndex: false });
        }

        const fetched = await Promise.all(items.map(async (it) => {
          const r = await fetch(`./${encodeURI(it.path)}`);
          if (!r.ok) throw new Error(`HTTP ${r.status} for ${it.path}`);
          return { ...it, md: await r.text() };
        }));

        statusEl.textContent = `Rendering ${fetched.length} documents & diagrams…`;
        bundle.textContent = "";

        const cover = document.createElement("div");
        cover.className = "print-cover";
        const kicker = document.createElement("div");
        kicker.className = "print-cover-kicker";
        kicker.textContent = "The AI Security Primer — Section Export";
        const h1 = document.createElement("h1");
        h1.textContent = `${sec.emoji} ${sec.title}`;
        const meta = document.createElement("p");
        const today = new Date().toISOString().slice(0, 10);
        meta.textContent = `${sec.pages.length} chapters · Generated ${today}`;
        const tocTitle = document.createElement("h2");
        tocTitle.textContent = "Contents";
        const toc = document.createElement("ol");
        fetched.filter(f => !f.isIndex).forEach((f, idx) => {
          const li = document.createElement("li");
          const a = document.createElement("a");
          a.href = `#ch-${idx}`;
          a.textContent = `${f.id} · ${f.title}`;
          li.appendChild(a);
          toc.appendChild(li);
        });
        cover.append(kicker, h1, meta, tocTitle, toc);
        bundle.appendChild(cover);
        bundle.classList.add("render-offscreen");

        const sectionChapterMap = new Map();
        for (let idx = 0; idx < fetched.length; idx++) {
          const docItem = fetched[idx];
          sectionChapterMap.set(docItem.path, {
            chId: docItem.isIndex ? "ch-index" : `ch-${idx - 1}`,
            prefix: `p${idx}`
          });
        }

        for (let idx = 0; idx < fetched.length; idx++) {
          const docItem = fetched[idx];
          const secEl = document.createElement("section");
          secEl.className = "print-chapter";
          secEl.id = docItem.isIndex ? "ch-index" : `ch-${idx - 1}`;
          bundle.appendChild(secEl);
          await renderMarkdownInto(secEl, docItem.md, docItem.path, {
            expandDetails: expand,
            forceLightMermaid: true,
            stripNav: true,
            idPrefix: `p${idx}`,
            sectionMap: sectionChapterMap
          });
        }

        bundle.classList.remove("render-offscreen");
        document.body.classList.add("printing-bundle");
        document.title = `${sec.title} — The AI Security Primer`;
        statusEl.textContent = "";
        hideExportPopover();

        printCleanup = () => {
          document.body.classList.remove("printing-bundle");
          bundle.classList.remove("render-offscreen");
          bundle.textContent = "";
          document.title = prevTitle;
          pageBtn.disabled = false;
          secBtn.disabled = false;
          statusEl.textContent = "";
          document.getElementById("export-btn").focus();
        };
        window.print();
      } catch (err) {
        bundle.classList.remove("render-offscreen");
        document.body.classList.remove("printing-bundle");
        bundle.textContent = "";
        statusEl.textContent = `Export failed: ${err.message || err}`;
        pageBtn.disabled = false;
        secBtn.disabled = false;
      }
    }

    window.addEventListener("afterprint", () => {
      if (typeof printCleanup === "function") {
        const fn = printCleanup;
        printCleanup = null;
        fn();
      }
    });

    // Expose hook for automated headless PDF bundle testing cleanly
    window.__aspReader = { exportCurrentPagePdf, exportSectionPdf, loadRoute };

    function setSidebarCollapsed(collapsed) {
      const sb = document.getElementById("sidebar");
      const bd = document.getElementById("side-backdrop");
      sb.classList.toggle("collapsed", collapsed);
      bd.classList.toggle("is-open", !collapsed && mobileQuery.matches);
      document.getElementById("toggle-side").setAttribute("aria-expanded", String(!collapsed));
    }

    if (mobileQuery.matches) {
      setSidebarCollapsed(true);
    }

    document.getElementById("toggle-side").addEventListener("click", () => {
      const isCollapsed = document.getElementById("sidebar").classList.contains("collapsed");
      setSidebarCollapsed(!isCollapsed);
    });
    document.getElementById("close-side").addEventListener("click", () => {
      setSidebarCollapsed(true);
      document.getElementById("toggle-side").focus();
    });
    document.getElementById("side-backdrop").addEventListener("click", () => {
      setSidebarCollapsed(true);
    });
    document.getElementById("sidebar-nav").addEventListener("click", (ev) => {
      if (mobileQuery.matches && ev.target.closest(".side-link")) {
        setSidebarCollapsed(true);
      }
    });
    mobileQuery.addEventListener("change", (ev) => {
      setSidebarCollapsed(ev.matches);
    });

    async function ensureSearchIndex() {
      if (searchIndex) return searchIndex;
      try {
        const r = await fetch("./search-index.json");
        if (r.ok) searchIndex = await r.json();
      } catch (_) {}
      return searchIndex || [];
    }

    function runFullTextSearch(qRaw) {
      const meta = document.getElementById("search-meta");
      const out = document.getElementById("search-results");
      out.textContent = "";
      const q = qRaw.trim().toLowerCase();
      if (!q) {
        meta.textContent = `Indexed ${searchIndex ? searchIndex.length : 0} chapters and labs. Try "RFC 8707", "CVE-2025-32711", or "cache_salt".`;
        return;
      }
      const docs = searchIndex || [];
      const hits = [];
      for (const doc of docs) {
        const hayTitle = `${doc.id} ${doc.title}`.toLowerCase();
        const headingHit = (doc.headings || []).find(h => h.text.toLowerCase().includes(q));
        const bodyIdx = (doc.text || "").toLowerCase().indexOf(q);
        if (!hayTitle.includes(q) && !headingHit && bodyIdx === -1) continue;
        const score = (hayTitle.includes(q) ? 10 : 0) + (headingHit ? 4 : 0) + (bodyIdx !== -1 ? 1 : 0);
        let snip = "";
        if (bodyIdx !== -1) {
          const start = Math.max(0, bodyIdx - 55);
          const end = Math.min(doc.text.length, bodyIdx + q.length + 115);
          snip = (start > 0 ? "…" : "") + doc.text.slice(start, end) + (end < doc.text.length ? "…" : "");
        } else if (headingHit) {
          snip = `Section: ${headingHit.text}`;
        }
        hits.push({ doc, headingHit, snip, score });
      }
      hits.sort((a, b) => b.score - a.score);
      const top = hits.slice(0, 30);
      meta.textContent = `${hits.length} match${hits.length === 1 ? "" : "es"}${hits.length > 30 ? " (showing top 30)" : ""}`;
      for (const h of top) {
        const a = document.createElement("a");
        a.className = "search-hit";
        a.href = h.headingHit ? `#/${h.doc.path}::${h.headingHit.id}` : `#/${h.doc.path}`;
        a.addEventListener("click", () => {
          const sd = document.getElementById("search-dialog");
          if (sd.open) sd.close();
        });
        const tt = document.createElement("div");
        tt.className = "search-hit-title";
        tt.textContent = `${h.doc.id ? h.doc.id + " · " : ""}${h.doc.title}`;
        const pp = document.createElement("div");
        pp.className = "search-hit-path";
        pp.textContent = `${h.doc.path}${h.doc.readingMinutes ? ` · ~${h.doc.readingMinutes} min` : ""}`;
        a.append(tt, pp);
        if (h.snip) {
          const sp = document.createElement("div");
          sp.className = "search-hit-snip";
          const lower = h.snip.toLowerCase();
          const idx = lower.indexOf(q);
          if (idx >= 0) {
            sp.append(
              document.createTextNode(h.snip.slice(0, idx)),
              Object.assign(document.createElement("mark"), { textContent: h.snip.slice(idx, idx + q.length) }),
              document.createTextNode(h.snip.slice(idx + q.length))
            );
          } else {
            sp.textContent = h.snip;
          }
          a.appendChild(sp);
        }
        out.appendChild(a);
      }
    }

    async function openSearchModal(initialQuery = "") {
      const dlg = document.getElementById("search-dialog");
      const inp = document.getElementById("search-input");
      if (typeof dlg.showModal === "function" && !dlg.open) dlg.showModal();
      await ensureSearchIndex();
      if (initialQuery) inp.value = initialQuery;
      runFullTextSearch(inp.value);
      inp.focus();
    }

    document.getElementById("search-btn").addEventListener("click", () => openSearchModal());
    document.getElementById("search-close").addEventListener("click", () => document.getElementById("search-dialog").close());
    document.getElementById("search-input").addEventListener("input", (e) => runFullTextSearch(e.target.value));
    document.getElementById("lightbox-close").addEventListener("click", () => document.getElementById("mermaid-lightbox").close());

    function adjustLightboxZoom(deltaOrReset) {
      const stage = document.getElementById("lightbox-stage");
      const svg = stage.querySelector("svg");
      if (!svg) return;
      const cur = Number(stage.dataset.zoom || "1");
      const next = deltaOrReset === 0 ? 1 : Math.min(3.5, Math.max(0.5, Number((cur + deltaOrReset).toFixed(2))));
      stage.dataset.zoom = String(next);
      svg.style.transform = `scale(${next})`;
      document.getElementById("zoom-reset").textContent = `${Math.round(next * 100)}%`;
    }
    document.getElementById("zoom-in").addEventListener("click", () => adjustLightboxZoom(0.25));
    document.getElementById("zoom-out").addEventListener("click", () => adjustLightboxZoom(-0.25));
    document.getElementById("zoom-reset").addEventListener("click", () => adjustLightboxZoom(0));

    // Fallback light-dismiss for Safari/browsers without <dialog closedby="any">
    ["search-dialog", "mermaid-lightbox"].forEach(id => {
      const dlg = document.getElementById(id);
      if (dlg && !("closedBy" in HTMLDialogElement.prototype)) {
        dlg.addEventListener("click", (ev) => {
          if (ev.target !== dlg) return;
          const r = dlg.getBoundingClientRect();
          const inside = r.top <= ev.clientY && ev.clientY <= r.bottom && r.left <= ev.clientX && ev.clientX <= r.right;
          if (!inside) dlg.close();
        });
      }
    });

    document.addEventListener("keydown", (ev) => {
      if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === "k") {
        ev.preventDefault();
        openSearchModal();
      } else if (ev.key === "Escape" && mobileQuery.matches && !document.getElementById("sidebar").classList.contains("collapsed")) {
        setSidebarCollapsed(true);
      }
    });

    document.getElementById("side-filter").addEventListener("input", async (e) => {
      const q = e.target.value.trim().toLowerCase();
      let matchingPaths = null;
      if (q.length >= 2) {
        const docs = await ensureSearchIndex();
        matchingPaths = new Set();
        for (const d of docs) {
          if (`${d.id} ${d.title} ${d.text || ""}`.toLowerCase().includes(q)) {
            matchingPaths.add(d.path);
          }
        }
      }
      const visibleCounts = new Map();
      document.querySelectorAll(".side-link").forEach(a => {
        const titleHit = a.textContent.toLowerCase().includes(q);
        const bodyHit = matchingPaths ? matchingPaths.has(a.dataset.path) : false;
        const hidden = Boolean(q) && !titleHit && !bodyHit;
        a.classList.toggle("hidden", hidden);
        if (!hidden && a.dataset.secKey) {
          visibleCounts.set(a.dataset.secKey, (visibleCounts.get(a.dataset.secKey) || 0) + 1);
        }
      });
      document.querySelectorAll(".side-group").forEach(grp => {
        const key = grp.dataset.secKey;
        const hasMatch = Boolean(q) ? ((visibleCounts.get(key) || 0) > 0 || grp.textContent.toLowerCase().includes(q)) : true;
        grp.classList.toggle("hidden", !hasMatch);
      });
    });

    document.getElementById("theme-toggle").addEventListener("click", async () => {
      const target = resolvedScheme() === "dark" ? "light" : "dark";
      const osScheme = osDarkQuery.matches ? "dark" : "light";
      try {
        if (target !== osScheme) localStorage.setItem("color-scheme", target);
        else localStorage.removeItem("color-scheme");
      } catch (_) {}
      metaScheme.content = target !== osScheme ? target : "light dark";
      // Clear stale data-processed on closed details diagrams so they re-render cleanly when expanded
      document.querySelectorAll("details:not([open]) pre.mermaid").forEach(p => p.removeAttribute("data-processed"));
      await renderMermaidsIn(document.getElementById("content"), mermaidThemeName(), false);
    });

    window.addEventListener("storage", async (e) => {
      if (e.key !== "color-scheme") return;
      const v = e.newValue === "dark" || e.newValue === "light" ? e.newValue : "light dark";
      metaScheme.content = v;
      document.querySelectorAll("details:not([open]) pre.mermaid").forEach(p => p.removeAttribute("data-processed"));
      await renderMermaidsIn(document.getElementById("content"), mermaidThemeName(), false);
    });

    osDarkQuery.addEventListener("change", async () => {
      if (metaScheme.content === "light dark") {
        document.querySelectorAll("details:not([open]) pre.mermaid").forEach(p => p.removeAttribute("data-processed"));
        await renderMermaidsIn(document.getElementById("content"), mermaidThemeName(), false);
      }
    });

    document.getElementById("export-page-btn").addEventListener("click", exportCurrentPagePdf);
    document.getElementById("export-section-btn").addEventListener("click", () => {
      const key = document.getElementById("export-section-select").value;
      exportSectionPdf(key);
    });

    window.addEventListener("hashchange", loadRoute);

    (async () => {
      try {
        const res = await fetch("./site-manifest.json");
        manifest = await res.json();
        dirsWithReadme = new Set(manifest.dirsWithReadme || []);
        if (manifest.repoUrl) {
          document.getElementById("github-link").href = manifest.repoUrl;
        }
        buildSidebar(manifest);
        await loadRoute();
      } catch (err) {
        document.getElementById("content").textContent = `Failed to initialize reader: ${err.message || err}`;
      }
    })();
  })();
</script>
</body>
</html>
""".replace("__CSP_META__", CSP_META).replace("__REPO_URL__", REPO_URL)

NOT_FOUND_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Redirecting — The AI Security Primer</title>
</head>
<body>
  <p>Redirecting to reader…</p>
  <script>
    (function () {
      var p = location.pathname;
      var markers = [
        "/00-start-here", "/01-security-fundamentals", "/02-how-ai-and-agents-work",
        "/03-why-ai-breaks-security", "/04-attack-classes", "/05-classic-ml-attacks",
        "/06-breach-anatomies", "/07-defenses", "/08-system-design", "/09-practice",
        "/labs", "/diagrams", "/templates", "/translations"
      ];
      for (var i = 0; i < markers.length; i++) {
        var idx = p.indexOf(markers[i]);
        if (idx >= 0) {
          var base = p.slice(0, idx + 1);
          var rel = p.slice(idx + 1).replace(/^\/+/, "");
          location.replace(base + "#/" + encodeURI(rel));
          return;
        }
      }
      location.replace("./");
    })();
  </script>
</body>
</html>
"""


def read_meta(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    lines = "\n".join(path.read_text(encoding="utf-8").splitlines()[:3])
    m = META_RE.search(lines)
    if not m:
        return {}
    return dict(kv.split("=", 1) for kv in m.group(1).split() if "=" in kv)


def count_atlas_incidents() -> int:
    atlas = ROOT / "06-breach-anatomies" / "incident-atlas.md"
    if not atlas.exists():
        return 0
    return sum(1 for ln in atlas.read_text(encoding="utf-8").splitlines() if ATLAS_ROW_RE.match(ln))


def collect_manifest(dirs_with_readme: list[str]) -> dict:
    curriculum = json.loads((ROOT / "scripts" / "curriculum.json").read_text(encoding="utf-8"))
    atlas_count = count_atlas_incidents()
    sections: list[dict] = []
    reviewed = 0
    drafts = 0
    total = 0

    for part in curriculum["parts"]:
        pages: list[dict] = []
        base = ROOT / part["dir"]
        for entry in part["entries"]:
            p = (base / entry["slug"] / "README.md") if part.get("folder_per_entry") else (base / f"{entry['slug']}.md")
            status = read_meta(p).get("status", "planned")
            total += 1
            if status == "reviewed":
                reviewed += 1
            elif status == "draft":
                drafts += 1
            pages.append({
                "id": entry["id"],
                "title": entry["title"],
                "path": p.relative_to(ROOT).as_posix(),
                "status": status,
                "level": entry.get("level", ""),
            })
        if part["key"] == "part6":
            atlas_path = ROOT / "06-breach-anatomies" / "incident-atlas.md"
            pages.append({
                "id": "ATLAS",
                "title": f"Incident Atlas ({atlas_count} incidents)",
                "path": "06-breach-anatomies/incident-atlas.md",
                "status": read_meta(atlas_path).get("status", "draft"),
                "level": "101",
                "badge": "🗂️",
            })
        sections.append({
            "key": part["key"],
            "emoji": part["emoji"],
            "title": part["title"],
            "shortTitle": part["title"].split(" — ")[0],
            "indexPath": f"{part['dir']}/README.md",
            "pages": pages,
        })

    lab_pages: list[dict] = []
    labs_ready = 0
    for lab in curriculum["labs"]:
        p = ROOT / "labs" / lab["slug"] / "README.md"
        if (ROOT / "labs" / lab["slug"] / "lab.py").exists():
            labs_ready += 1
        st = read_meta(p).get("status", "planned")
        lab_pages.append({
            "id": lab["id"],
            "title": lab["title"],
            "path": p.relative_to(ROOT).as_posix(),
            "status": st,
            "level": "",
            "badge": "🧪" if st != "planned" else "🚧",
        })
    sections.append({
        "key": "labs",
        "emoji": "🧪",
        "title": "Break-and-Fix Labs",
        "shortTitle": "Labs",
        "indexPath": "labs/README.md",
        "pages": lab_pages,
    })

    return {
        "title": "The AI Security Primer",
        "repoUrl": REPO_URL,
        "atlasCount": atlas_count,
        "progress": {
            "reviewed": reviewed,
            "drafts": drafts,
            "total": total,
            "labsReady": labs_ready,
            "labsTotal": len(curriculum["labs"]),
        },
        "dirsWithReadme": sorted(dirs_with_readme),
        "sections": sections,
    }


def _ignore_nonpublic(_dirpath: str, names: list[str]) -> set[str]:
    return {
        n for n in names
        if n.startswith(".")
        or n in {"__pycache__", "node_modules", "dist"}
        or n.endswith((".pyc", ".pyo"))
        or n == "captured.jsonl"
    }


def copy_public_tree(out_dir: Path) -> list[str]:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")

    for name in PUBLIC_ROOT_FILES:
        src = ROOT / name
        if src.is_file():
            shutil.copy2(src, out_dir / name)

    for rel_dir in PUBLIC_DIRS:
        src_dir = ROOT / rel_dir
        if src_dir.is_dir():
            shutil.copytree(src_dir, out_dir / rel_dir, ignore=_ignore_nonpublic)

    curriculum_src = ROOT / "scripts" / "curriculum.json"
    if curriculum_src.is_file():
        (out_dir / "scripts").mkdir(parents=True, exist_ok=True)
        shutil.copy2(curriculum_src, out_dir / "scripts" / "curriculum.json")

    dirs_with_readme = [""]
    for p in out_dir.rglob("README.md"):
        rel_parent = p.parent.relative_to(out_dir).as_posix()
        dirs_with_readme.append("" if rel_parent == "." else rel_parent)
    return sorted(set(dirs_with_readme))


def _slug_gh(text: str) -> str:
    s = text.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s)
    return re.sub(r"\s", "-", s)


def collect_search_index(manifest: dict) -> list[dict]:
    """Build compact searchable index across all pages for instant full-text & heading lookup."""
    records: list[dict] = []
    seen: set[str] = set()
    items: list[dict] = [{"id": "HOME", "title": "Home (Master Hub)", "path": "README.md"}]
    for sec in manifest["sections"]:
        items.append({"id": sec["shortTitle"], "title": sec["title"], "path": sec["indexPath"]})
        items.extend(sec["pages"])

    heading_re = re.compile(r"^\s{0,3}(#{2,3})\s+(.+?)\s*$", re.M)
    mermaid_re = re.compile(r"```mermaid.*?```", re.S)
    code_re = re.compile(r"```.*?```", re.S)
    comment_re = re.compile(r"<!--.*?-->", re.S)

    for item in items:
        rel = item["path"]
        if rel in seen:
            continue
        seen.add(rel)
        p = ROOT / rel
        if not p.is_file():
            continue
        raw = p.read_text(encoding="utf-8")
        no_comments = comment_re.sub(" ", raw)
        no_mermaid = mermaid_re.sub(" ", no_comments)
        no_code = code_re.sub(" ", no_mermaid)
        plain_for_count = re.sub(r"[#*>`|_~\[\]()]+", " ", no_code)
        words = len([w for w in plain_for_count.split() if w])
        reading_mins = max(1, round(words / 200)) if words >= 40 else 1

        counts: dict[str, int] = {}
        headings: list[dict] = []
        for hm in heading_re.finditer(no_code):
            htxt = re.sub(r"[`*_]+", "", hm.group(2)).strip()
            base = _slug_gh(htxt)
            counts[base] = counts.get(base, 0) + 1
            hid = f"{base}-{counts[base] - 1}" if counts[base] > 1 else base
            headings.append({"level": len(hm.group(1)), "text": htxt, "id": hid})

        searchable = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", no_comments)).strip()
        records.append({
            "id": item.get("id", ""),
            "title": item.get("title", rel),
            "path": rel,
            "readingMinutes": reading_mins,
            "headings": headings[:40],
            "text": searchable,
        })
    return records


def build_site(out_dir: Path) -> Path:
    out_dir = out_dir.resolve()
    dirs_with_readme = copy_public_tree(out_dir)
    manifest = collect_manifest(dirs_with_readme)
    search_index = collect_search_index(manifest)
    (out_dir / "site-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (out_dir / "search-index.json").write_text(json.dumps(search_index, separators=(",", ":")) + "\n", encoding="utf-8")
    (out_dir / "index.html").write_text(INDEX_HTML, encoding="utf-8")
    (out_dir / "404.html").write_text(NOT_FOUND_HTML, encoding="utf-8")
    return out_dir


def _pick_port(preferred: int) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(("127.0.0.1", preferred)) != 0:
            return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def serve_site(out_dir: Path, preferred_port: int) -> int:
    port = _pick_port(preferred_port)
    site_root = out_dir.resolve()
    http_csp = CSP_META + "; frame-ancestors 'none'"

    class HardenedHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(site_root), **kwargs)

        def _send_security_headers(self) -> None:
            self.send_header("Content-Security-Policy", http_csp)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cache-Control", "no-store")

        def _reject(self, code: int, msg: str) -> None:
            payload = html.escape(msg).encode("utf-8")
            # send_response() already appends _send_security_headers() once cleanly
            self.send_response(code)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def _check_request(self) -> bool:
            allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
            host = (self.headers.get("Host") or "").strip().lower()
            if host not in allowed_hosts:
                self._reject(403, f"Forbidden Host header: {host!r}")
                return False
            origin = self.headers.get("Origin")
            if origin is not None and origin.strip().lower() not in {f"http://{h}" for h in allowed_hosts}:
                self._reject(403, f"Forbidden Origin header: {origin!r}")
                return False
            if (self.headers.get("Sec-Fetch-Site") or "").strip().lower() == "cross-site":
                self._reject(403, "Cross-site requests are forbidden")
                return False
            raw_path = unquote(self.path.split("?", 1)[0]).lstrip("/")
            if raw_path and any(part.startswith(".") for part in Path(raw_path).parts):
                self._reject(403, "Dot-prefixed paths are forbidden")
                return False
            return True

        def end_headers(self) -> None:
            # SimpleHTTPRequestHandler calls end_headers for static responses
            super().end_headers()

        def send_head(self):  # type: ignore[override]
            if not self._check_request():
                return None
            return super().send_head()

        def guess_type(self, path: str) -> str:
            if path.endswith(".md"):
                return "text/markdown; charset=utf-8"
            return mimetypes.guess_type(path)[0] or "application/octet-stream"

        def send_response(self, code: int, message: str | None = None) -> None:
            super().send_response(code, message)
            self._send_security_headers()

        def log_message(self, fmt: str, *args) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", port), HardenedHandler)
    print(f"PREVIEW_URL=http://127.0.0.1:{port}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Build static GitHub Pages HTML reader for ai-security-primer.")
    ap.add_argument("--out", default="dist/site", help="Output directory relative to repo root or absolute path (default: dist/site)")
    ap.add_argument("--serve", type=int, nargs="?", const=8765, help="Serve built site on loopback (default port: 8765)")
    args = ap.parse_args()

    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    built = build_site(out_path)
    print(f"Built static site at {built.relative_to(ROOT) if built.is_relative_to(ROOT) else built}")
    if args.serve is not None:
        return serve_site(built, args.serve)
    return 0


if __name__ == "__main__":
    sys.exit(main())
