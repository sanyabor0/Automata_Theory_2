#!/usr/bin/env python3
"""CYK (CNF) and Earley recognizers for character-level JFLAP grammars."""
from collections import defaultdict
from pathlib import Path
import argparse
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent

def load_grammar(path):
    rules = defaultdict(set)
    productions = ET.parse(path).findall("./production")
    if not productions:
        raise ValueError("No rules")
    start = productions[0].findtext("left")
    for p in productions:
        lhs, rhs = p.findtext("left"), p.findtext("right") or ""
        if len(lhs) != 1 or not lhs.isascii() or not lhs.isupper():
            raise ValueError("Use one uppercase letter per nonterminal")
        rules[lhs].add(rhs)
    return start, dict(rules)

def cyk(word, start, rules):
    """Return membership and triangular table T[length-1][start_index]."""
    terminal, pair = defaultdict(set), defaultdict(set)
    nullable_start = False
    for lhs, rhss in rules.items():
        for rhs in rhss:
            if len(rhs) == 1 and rhs not in rules:
                terminal[rhs].add(lhs)
            elif len(rhs) == 2 and all(c in rules for c in rhs):
                pair[tuple(rhs)].add(lhs)
            elif rhs == "" and lhs == start and not any(
                start in r for rs in rules.values() for r in rs
            ):
                nullable_start = True
            else:
                raise ValueError(f"Not CNF: {lhs} -> {rhs}")
    n = len(word)
    if not n:
        return nullable_start, []
    table = [[set() for _ in range(n-length+1)] for length in range(1,n+1)]
    for i, c in enumerate(word):
        table[0][i].update(terminal[c])
    for length in range(2,n+1):
        for i in range(n-length+1):
            for k in range(1,length):
                for b in table[k-1][i]:
                    for c in table[length-k-1][i+k]:
                        table[length-1][i].update(pair[b,c])
    return start in table[-1][0], table

def earley(word, start, rules):
    """Items (lhs, rhs, dot, origin), columns indexed by consumed length."""
    n = len(word)
    chart = [set() for _ in range(n+1)]
    augmented = ("@", start, 0, 0)
    chart[0].add(augmented)
    for i in range(n+1):
        # Fixed point handles recursive and nullable productions, independent
        # of item visitation order. Sets remove duplicate items.
        changed = True
        while changed:
            before = len(chart[i])
            for lhs, rhs, dot, origin in tuple(chart[i]):
                if dot == len(rhs):
                    # Complete: advance items that were waiting at origin.
                    for a, r, d, o in tuple(chart[origin]):
                        if d < len(r) and r[d] == lhs:
                            chart[i].add((a,r,d+1,o))
                elif rhs[dot] in rules:
                    # Predict the next nonterminal.
                    for r in rules[rhs[dot]]:
                        chart[i].add((rhs[dot],r,0,i))
                elif i < n and rhs[dot] == word[i]:
                    # Scan exactly one terminal.
                    chart[i+1].add((lhs,rhs,dot+1,origin))
            changed = len(chart[i]) != before
    return ("@", start, 1, 0) in chart[n], chart

def show_table(word, table):
    print("CYK: rows by substring length; each cell: set of nonterminals")
    print("input:", " ".join(word))
    for k,row in enumerate(table,1):
        print(f"{k:2} :", " | ".join("".join(sorted(x)) or "-" for x in row))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("words", nargs="*")
    parser.add_argument("--grammar", type=Path, default=ROOT/"Variant10_CNF.jff")
    parser.add_argument("--file", type=Path, help="one input per line")
    parser.add_argument("--algorithm", choices=["cyk","earley","both"], default="both")
    parser.add_argument("--table", action="store_true")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    start, rules = load_grammar(args.grammar)
    words = args.words + (args.file.read_text().splitlines() if args.file else [])
    if args.test:
        words = (ROOT/"tests.txt").read_text().splitlines()
    if not words:
        parser.error("provide words, --file or --test")
    expected = [True]*8+[False]*6
    for i,word in enumerate(words):
        results = {}
        if args.algorithm in ("cyk","both"):
            accepted, table = cyk(word,start,rules)
            results["CYK"] = accepted
            if args.table: show_table(word,table)
        if args.algorithm in ("earley","both"):
            accepted, chart = earley(word,start,rules)
            results["Earley"] = accepted
            if args.table: print("Earley items by column:",*[len(c) for c in chart])
        print(f"{word or 'ε':20} " + "  ".join(f"{k}: {'Accept' if v else 'Reject'}" for k,v in results.items()))
        if args.test:
            assert all(v == expected[i] for v in results.values()), word
    if args.test:
        print(f"{len(words)}/{len(words)} tests passed")

if __name__ == "__main__":
    main()
