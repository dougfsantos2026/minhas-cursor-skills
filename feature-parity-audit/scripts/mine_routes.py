#!/usr/bin/env python3
"""Recon do mapa de rotas de uma aplicacao web, sem login.

Baixa o HTML com user-agent de navegador, coleta os bundles JS referenciados e
extrai as strings que parecem rota (`/patients`, `/financial/commissions`, ...),
agrupando por modulo. Serve para descobrir a superficie de funcionalidades de um
produto antes de gastar interacao de navegador.

Rota encontrada aqui é pista, não evidência: confirme dentro do produto.

Uso:
    python mine_routes.py https://app.exemplo.com/login
    python mine_routes.py http://localhost:3000 --out audit/recon-meu-app.md
    python mine_routes.py https://app.exemplo.com --max-assets 30 --include-external

Somente stdlib.
"""

from __future__ import annotations

import argparse
import datetime as dt
import gzip
import io
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zlib

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
)

# Hosts de terceiros que só trazem ruído (analytics, tag manager, captcha, CDN de lib).
NOISY_HOSTS = (
    "googletagmanager.com",
    "google-analytics.com",
    "google.com/recaptcha",
    "gstatic.com",
    "facebook.net",
    "facebook.com",
    "hs-scripts.com",
    "hs-analytics.net",
    "clarity.ms",
    "plausible",
    "bugsnag",
    "sentry",
    "hotjar",
    "intercom",
    "maxcdn.com",
    "jquery.com",
    "cloudflareinsights",
    "doubleclick.net",
)

SCRIPT_SRC = re.compile(r"""<script[^>]+src=["']([^"']+)["']""", re.I)
MODULE_PRELOAD = re.compile(
    r"""<link[^>]+(?:rel=["'](?:modulepreload|preload)["'][^>]*href|href)=["']([^"']+\.m?js[^"']*)["']""",
    re.I,
)
ANCHOR_HREF = re.compile(r"""<a[^>]+href=["'](/[^"'#?]*)["']""", re.I)

# Strings entre quotes que começam com / e parecem caminho de rota.
ROUTE_IN_STRING = re.compile(r"""['"`](/[a-zA-Z0-9][a-zA-Z0-9_\-/.:]{1,79})['"`]""")

ASSET_SUFFIXES = (
    ".js",
    ".mjs",
    ".css",
    ".map",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".svg",
    ".webp",
    ".ico",
    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
    ".mp4",
    ".webm",
    ".pdf",
    ".txt",
    ".xml",
)

ASSET_PREFIXES = (
    "/assets/",
    "/static/",
    "/_next/static/",
    "/build/",
    "/dist/",
    "/packs/",
    "/vite/",
    "/@vite/",
    "/@fs/",
    "/node_modules/",
    "/favicon",
    "/fonts/",
    "/images/",
    "/img/",
    "/media/",
)

BLOCKLIST_EXACT = {"/", "//", "/#", "/*", "/g", "/i", "/m", "/s", "/u", "/y", "/gi", "/gm"}


def fetch(url: str, timeout: int) -> tuple[str, str, int]:
    """Retorna (texto, url_final, status). Lança urllib.error em falha."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        encoding = (resp.headers.get("Content-Encoding") or "").lower()
        if encoding == "gzip":
            raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
        elif encoding == "deflate":
            raw = zlib.decompress(raw, -zlib.MAX_WBITS)
        return raw.decode("utf-8", errors="replace"), resp.geturl(), resp.status


def is_noisy(url: str) -> bool:
    return any(host in url for host in NOISY_HOSTS)


def collect_asset_urls(html: str, base_url: str, include_external: bool) -> list[str]:
    found: list[str] = []
    for pattern in (SCRIPT_SRC, MODULE_PRELOAD):
        for match in pattern.findall(html):
            src = match.strip()
            if not src or src.startswith("data:"):
                continue
            absolute = urllib.parse.urljoin(base_url, src)
            if not absolute.startswith(("http://", "https://")):
                continue
            if is_noisy(absolute):
                continue
            if not include_external:
                base_host = urllib.parse.urlparse(base_url).hostname or ""
                asset_host = urllib.parse.urlparse(absolute).hostname or ""
                # Mesmo host, ou CDN de assets do mesmo dominio raiz (assets.exemplo.com).
                root = ".".join(base_host.split(".")[-2:])
                if root and not asset_host.endswith(root):
                    continue
            if absolute not in found:
                found.append(absolute)
    return found


def looks_like_route(path: str) -> bool:
    if path in BLOCKLIST_EXACT or len(path) < 3:
        return False
    lowered = path.lower()
    if lowered.startswith(ASSET_PREFIXES):
        return False
    if lowered.endswith(ASSET_SUFFIXES) and not lowered.endswith((".json", ".js.json")):
        return False
    if "//" in path[1:] or path.endswith(("/*", "*")):
        return False
    first = path[1:].split("/", 1)[0]
    if not first or not first[0].isalpha():
        return False
    # Descarta fragmento de regex/versão do tipo /d+, /w, /2023.
    if re.fullmatch(r"[a-z]", first) or re.fullmatch(r"\d+", first):
        return False
    return True


def extract_routes(text: str) -> set[str]:
    return {m for m in ROUTE_IN_STRING.findall(text) if looks_like_route(m)}


def group_by_module(routes: set[str]) -> dict[str, list[str]]:
    groups: dict[str, list[str]] = {}
    for route in routes:
        module = route[1:].split("/", 1)[0]
        module = module.split(".")[0].split(":")[0]
        groups.setdefault(module, []).append(route)
    return {k: sorted(v) for k, v in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))}


def render(
    target: str,
    final_url: str,
    status: int,
    html_size: int,
    assets: list[tuple[str, int, str | None]],
    nav_links: list[str],
    groups: dict[str, list[str]],
) -> str:
    total = sum(len(v) for v in groups.values())
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    ok_assets = [a for a in assets if a[2] is None]
    lines = [
        f"# Recon de rotas — {target}",
        "",
        f"- Coletado em: {now}",
        f"- Página carregada: {final_url} (HTTP {status}, {html_size} bytes)",
        f"- Bundles analisados: {len(ok_assets)} de {len(assets)} referenciados",
        f"- Rotas candidatas: {total} em {len(groups)} módulos",
        "",
        "> Rota encontrada é pista, não evidência de funcionalidade pronta. Confirme dentro do produto.",
        "",
    ]

    if nav_links:
        lines += ["## Links de navegação no HTML", ""]
        lines += [f"- `{link}`" for link in nav_links]
        lines.append("")

    if groups:
        lines += ["## Rotas por módulo", ""]
        for module, routes in groups.items():
            lines.append(f"### `{module}` ({len(routes)})")
            lines += [f"- `{route}`" for route in routes]
            lines.append("")
    else:
        lines += [
            "## Rotas por módulo",
            "",
            "Nenhuma rota extraída. Possíveis motivos: app renderizado só no cliente com",
            "rotas geradas dinamicamente, bundles em host externo (use `--include-external`)",
            "ou página protegida por login. Nesse caso, levante as rotas pelo código-fonte.",
            "",
        ]

    lines += ["## Bundles analisados", ""]
    for url, size, error in assets:
        lines.append(f"- `{url}` — {'erro: ' + error if error else f'{size} bytes'}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extrai o mapa de rotas candidatas de uma aplicacao web (recon sem login).",
    )
    parser.add_argument("url", help="URL inicial (ex.: https://app.exemplo.com/login)")
    parser.add_argument("--out", help="arquivo markdown de saida (padrao: stdout)")
    parser.add_argument("--max-assets", type=int, default=15, help="maximo de bundles JS baixados (padrao: 15)")
    parser.add_argument("--timeout", type=int, default=30, help="timeout por requisicao em segundos (padrao: 30)")
    parser.add_argument(
        "--include-external",
        action="store_true",
        help="tambem baixa bundles de outros dominios (fora analytics conhecidos)",
    )
    args = parser.parse_args()

    try:
        html, final_url, status = fetch(args.url, args.timeout)
    except urllib.error.HTTPError as exc:
        print(f"erro: {args.url} respondeu HTTP {exc.code}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001 - recon nao deve explodir por rede
        print(f"erro: nao foi possivel carregar {args.url}: {exc}", file=sys.stderr)
        return 1

    routes = extract_routes(html)
    nav_links = sorted({m for m in ANCHOR_HREF.findall(html) if looks_like_route(m)})

    asset_urls = collect_asset_urls(html, final_url, args.include_external)
    if len(asset_urls) > args.max_assets:
        print(
            f"aviso: {len(asset_urls)} bundles referenciados, analisando os {args.max_assets} primeiros "
            f"(use --max-assets para mudar)",
            file=sys.stderr,
        )
        asset_urls = asset_urls[: args.max_assets]

    assets: list[tuple[str, int, str | None]] = []
    for url in asset_urls:
        try:
            body, _, _ = fetch(url, args.timeout)
        except Exception as exc:  # noqa: BLE001
            assets.append((url, 0, str(exc)))
            continue
        assets.append((url, len(body), None))
        routes |= extract_routes(body)

    report = render(args.url, final_url, status, len(html), assets, nav_links, group_by_module(routes))

    if args.out:
        import os

        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(report)
        total = sum(1 for _ in routes)
        print(f"ok: {total} rotas candidatas -> {args.out}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
