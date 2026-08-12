#!/usr/bin/env python3
"""Gera o relatorio de paridade de funcionalidades a partir do inventario CSV.

Calcula paridade geral e por modulo, monta o backlog ordenado por prioridade,
lista o que nao foi verificado e o que o app do usuario tem a mais que a
referencia. Faz as contas para o agente nao errar aritmetica.

Uso:
    python build_gap_report.py audit/inventario.csv -o audit/relatorio-paridade.md
    python build_gap_report.py audit/inventario.csv --fluxo F2,F3 -o audit/relatorio-fatia1.md
    python build_gap_report.py audit/inventario.csv --backlog-csv audit/backlog.csv

Schema esperado (ver assets/inventario-template.csv):
    fluxo,modulo,funcionalidade,prioridade,ref_status,meu_status,evidencia_ref,evidencia_meu,observacao

Status: ok | parcial | ausente | bloqueado | na
Prioridade: P0 | P1 | P2 | P3

Somente stdlib.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import sys
from collections import defaultdict

COLUMNS = [
    "fluxo",
    "modulo",
    "funcionalidade",
    "prioridade",
    "ref_status",
    "meu_status",
    "evidencia_ref",
    "evidencia_meu",
    "observacao",
]

STATUS = {"ok", "parcial", "ausente", "bloqueado", "na"}
PRIORITIES = ["P0", "P1", "P2", "P3"]
SCORE = {"ok": 1.0, "parcial": 0.5, "ausente": 0.0}
PRIORITY_LABEL = {
    "P0": "P0 — bloqueia a operação básica",
    "P1": "P1 — diferencial competitivo",
    "P2": "P2 — conveniência e ganho de tempo",
    "P3": "P3 — nicho ou cosmético",
}


def load(path: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"erro: colunas ausentes no CSV: {', '.join(missing)}")
        for index, row in enumerate(reader, start=2):  # linha 1 = cabecalho
            parsed = {k: (row.get(k) or "").strip() for k in COLUMNS}
            parsed["_linha"] = str(index)
            rows.append(parsed)
    return [r for r in rows if r["funcionalidade"]]


def validate(rows: list[dict[str, str]]) -> list[str]:
    problems: list[str] = []
    for row in rows:
        index = row["_linha"]
        for column in ("ref_status", "meu_status"):
            if row[column] not in STATUS:
                problems.append(f"linha {index}: {column}='{row[column]}' invalido (use {'|'.join(sorted(STATUS))})")
        if row["prioridade"] not in PRIORITIES:
            problems.append(f"linha {index}: prioridade='{row['prioridade']}' invalida (use P0|P1|P2|P3)")
        if row["meu_status"] in ("ok", "parcial") and not row["evidencia_meu"]:
            problems.append(f"linha {index}: meu_status='{row['meu_status']}' sem evidencia_meu")
        if row["ref_status"] in ("ok", "parcial") and not row["evidencia_ref"]:
            problems.append(f"linha {index}: ref_status='{row['ref_status']}' sem evidencia_ref")
    return problems


def is_comparable(row: dict[str, str]) -> bool:
    return row["ref_status"] in ("ok", "parcial") and row["meu_status"] in SCORE


def parity(rows: list[dict[str, str]]) -> tuple[float, float, int]:
    comparable = [r for r in rows if is_comparable(r)]
    if not comparable:
        return 0.0, 0.0, 0
    score = sum(SCORE[r["meu_status"]] for r in comparable)
    return score, score / len(comparable) * 100, len(comparable)


def counts(rows: list[dict[str, str]], column: str) -> dict[str, int]:
    result: dict[str, int] = defaultdict(int)
    for row in rows:
        result[row[column]] += 1
    return result


def table(header: list[str], body: list[list[str]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    lines += ["| " + " | ".join(cell.replace("|", "\\|") for cell in row) + " |" for row in body]
    lines.append("")
    return lines


def build(rows: list[dict[str, str]], source: str, reference: str, fluxos: list[str] | None = None) -> str:
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    score, percent, comparable_total = parity(rows)
    by_mine = counts(rows, "meu_status")

    gaps = [r for r in rows if is_comparable(r) and r["meu_status"] in ("ausente", "parcial")]
    gaps.sort(key=lambda r: (PRIORITIES.index(r["prioridade"]), r["modulo"], r["funcionalidade"]))
    advantages = [r for r in rows if r["ref_status"] == "ausente" and r["meu_status"] in ("ok", "parcial")]
    unverified = [r for r in rows if "bloqueado" in (r["ref_status"], r["meu_status"])]
    out_of_scope = [r for r in rows if r["meu_status"] == "na" or r["ref_status"] == "na"]

    title = f"# Relatório de paridade de funcionalidades — {reference}"
    if fluxos:
        title += f" (parcial: {', '.join(fluxos)})"

    lines = [
        title,
        "",
        f"- Gerado em: {now}",
        f"- Fonte: `{source}` ({len(rows)} funcionalidades inventariadas)",
        f"- Paridade geral: **{percent:.1f}%** ({score:.1f} de {comparable_total} comparáveis)",
        f"- Gaps: **{sum(1 for r in gaps if r['meu_status'] == 'ausente')} ausentes**, "
        f"**{sum(1 for r in gaps if r['meu_status'] == 'parcial')} parciais**",
        f"- Não verificado: {len(unverified)} | Fora de escopo: {len(out_of_scope)}",
        "",
        "Paridade considera apenas funcionalidades que a referência tem (`ok`/`parcial`) e que foram",
        "verificadas no app auditado. `ok` vale 1, `parcial` vale 0,5, `ausente` vale 0.",
        "",
        "## Resumo por status",
        "",
    ]
    lines += table(
        ["Status no meu app", "Funcionalidades"],
        [[status, str(by_mine.get(status, 0))] for status in ["ok", "parcial", "ausente", "bloqueado", "na"]],
    )

    lines += ["## Paridade por módulo", ""]
    modules = sorted({r["modulo"] for r in rows})
    module_rows = []
    for module in modules:
        module_items = [r for r in rows if r["modulo"] == module]
        module_score, module_percent, module_total = parity(module_items)
        module_gaps = [r for r in module_items if is_comparable(r) and r["meu_status"] != "ok"]
        p0p1 = sum(1 for r in module_gaps if r["prioridade"] in ("P0", "P1"))
        module_rows.append(
            [
                module,
                f"{module_percent:.0f}%" if module_total else "—",
                f"{module_score:.1f}/{module_total}" if module_total else "0/0",
                str(len(module_gaps)),
                str(p0p1),
            ]
        )
    module_rows.sort(key=lambda r: float(r[1].rstrip("%")) if r[1] != "—" else 999)
    lines += table(["Módulo", "Paridade", "Score", "Gaps", "Gaps P0/P1"], module_rows)

    lines += ["## Backlog priorizado", ""]
    if not gaps:
        lines += ["Nenhum gap identificado no escopo auditado.", ""]
    for priority in PRIORITIES:
        bucket = [r for r in gaps if r["prioridade"] == priority]
        if not bucket:
            continue
        lines += [f"### {PRIORITY_LABEL[priority]} ({len(bucket)})", ""]
        for row in bucket:
            marker = "ausente" if row["meu_status"] == "ausente" else "parcial"
            lines.append(f"- [ ] **{row['funcionalidade']}** — `{row['modulo']}` / {row['fluxo']} ({marker})")
            if row["observacao"]:
                lines.append(f"  - O que falta: {row['observacao']}")
            if row["evidencia_ref"]:
                lines.append(f"  - Referência: {row['evidencia_ref']}")
        lines.append("")

    lines += ["## Vantagens a preservar", ""]
    if advantages:
        lines += table(
            ["Funcionalidade", "Módulo", "Situação"],
            [[r["funcionalidade"], r["modulo"], r["meu_status"]] for r in advantages],
        )
    else:
        lines += ["Nenhuma funcionalidade registrada como exclusiva do app auditado.", ""]

    lines += ["## Não verificado", ""]
    if unverified:
        lines += table(
            ["Funcionalidade", "Módulo", "Referência", "Meu app", "Motivo"],
            [
                [r["funcionalidade"], r["modulo"], r["ref_status"], r["meu_status"], r["observacao"] or "—"]
                for r in unverified
            ],
        )
    else:
        lines += ["Nada pendente de verificação.", ""]

    if out_of_scope:
        lines += ["## Fora de escopo", ""]
        lines += table(
            ["Funcionalidade", "Módulo", "Motivo"],
            [[r["funcionalidade"], r["modulo"], r["observacao"] or "—"] for r in out_of_scope],
        )

    lines += [
        "## Bugs encontrados de passagem",
        "",
        "_Preencher manualmente: erros de console, requisições 4xx/5xx e validações furadas observadas",
        "durante a auditoria. Não são gaps de paridade._",
        "",
    ]
    return "\n".join(lines)


def write_backlog_csv(rows: list[dict[str, str]], path: str) -> int:
    gaps = [r for r in rows if is_comparable(r) and r["meu_status"] in ("ausente", "parcial")]
    gaps.sort(key=lambda r: (PRIORITIES.index(r["prioridade"]), r["modulo"], r["funcionalidade"]))
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(gaps)
    return len(gaps)


def main() -> int:
    parser = argparse.ArgumentParser(description="Gera o relatorio de paridade a partir do inventario CSV.")
    parser.add_argument("inventario", help="caminho do inventario CSV")
    parser.add_argument("-o", "--out", help="arquivo markdown de saida (padrao: stdout)")
    parser.add_argument(
        "--fluxo",
        help="relatorio parcial apenas destes fluxos, separados por virgula (ex.: F2,F3)",
    )
    parser.add_argument("--backlog-csv", help="tambem exporta o backlog (gaps) em CSV")
    parser.add_argument("--reference", default="referência", help="nome do produto de referencia, para o titulo")
    parser.add_argument("--strict", action="store_true", help="falha se houver problema de validacao")
    args = parser.parse_args()

    rows = load(args.inventario)
    if not rows:
        sys.exit("erro: inventario vazio")

    fluxos = None
    if args.fluxo:
        fluxos = [f.strip().upper() for f in args.fluxo.split(",") if f.strip()]
        rows = [r for r in rows if r["fluxo"].strip().upper() in fluxos]
        if not rows:
            sys.exit(f"erro: nenhuma linha do inventario com fluxo em {', '.join(fluxos)}")

    problems = validate(rows)
    if problems:
        print(f"validacao: {len(problems)} problema(s)", file=sys.stderr)
        for problem in problems[:40]:
            print(f"  - {problem}", file=sys.stderr)
        if len(problems) > 40:
            print(f"  ... e mais {len(problems) - 40}", file=sys.stderr)
        if args.strict:
            return 1

    report = build(rows, args.inventario, args.reference, fluxos)

    if args.out:
        import os

        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(report)
        print(f"ok: relatorio -> {args.out}")
    else:
        print(report)

    if args.backlog_csv:
        total = write_backlog_csv(rows, args.backlog_csv)
        print(f"ok: {total} gaps -> {args.backlog_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
