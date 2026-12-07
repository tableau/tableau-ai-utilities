#!/usr/bin/env python3
"""Conservative lexical/transport checks; not a Tableau parser or evaluator."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

VERSION = "2.0.0"
KEYWORDS = set("IF THEN ELSE ELSEIF END CASE WHEN AND OR NOT IN TRUE FALSE NULL".split())
OPERATORS = ("<", ">", "<=", ">=", "=", "==", "!=", "<>", "+", "-", "*", "/", "%", "^", "AND", "OR", "NOT", "IN")
CODE_TOKEN = re.compile(r"&(?:amp;)*(?:lt|gt|amp|quot|apos);|(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|[A-Za-z_][A-Za-z_0-9]*|<=|>=|<>|!=|==|[^\s]", re.IGNORECASE)
ENTITY = re.compile(r"&(?:amp;)*(?:lt|gt|amp|quot|apos);", re.IGNORECASE)
WORD = re.compile(r"[A-Za-z_][A-Za-z_0-9]*\Z")


def scan(formula: str) -> tuple[list[tuple[str, str]], list[str]]:
    """Keep identifiers, strings and date literals intact; discard comments."""
    result: list[tuple[str, str]] = []
    issues: list[str] = []
    index = 0
    while index < len(formula):
        char = formula[index]
        if char.isspace():
            index += 1
            continue
        if formula.startswith("//", index):
            ends = [v for v in (formula.find("\n", index), formula.find("\r", index)) if v >= 0]
            index = min(ends) if ends else len(formula)
            continue
        if formula.startswith("/*", index):
            end = formula.find("*/", index + 2)
            if end < 0:
                issues.append("unterminated block comment")
                break
            index = end + 2
            continue
        if char in "'\"[#":
            kind = "identifier" if char == "[" else "date" if char == "#" else "string"
            closer = "]" if char == "[" else char
            start = index
            index += 1
            closed = False
            while index < len(formula):
                if kind == "string" and formula[index] == "\\" and index + 1 < len(formula):
                    index += 2
                    continue
                if formula[index] == closer:
                    # Preserve doubled delimiters without interpreting their validity.
                    if kind != "date" and index + 1 < len(formula) and formula[index + 1] == closer:
                        index += 2
                        continue
                    index += 1
                    closed = True
                    break
                index += 1
            result.append((kind, formula[start:index]))
            if not closed:
                issues.append(f"unterminated {kind}")
            continue
        match = CODE_TOKEN.match(formula, index)
        assert match is not None
        result.append(("code", match.group()))
        index = match.end()
    return result, issues


def canonical_tokens(parts: list[tuple[str, str]]) -> list[str]:
    result = []
    for index, (kind, text) in enumerate(parts):
        if kind == "code" and WORD.fullmatch(text):
            if index + 1 < len(parts) and parts[index + 1] == ("code", "("):
                text = text.lower()
            elif text.upper() in KEYWORDS:
                text = text.upper()
        result.append(text)
    return result


def normalize(formula: str) -> str:
    """Canonical token spacing for comparison only; never submit it as a formula."""
    parts, issues = scan(formula)
    if issues:
        raise ValueError("; ".join(issues))
    return " ".join(canonical_tokens(parts))


def check_stored_formula(stored: str, expected_operators: list[str], expected: str | None = None) -> dict[str, object]:
    parts, issues = scan(stored)
    if not parts:
        issues.append("stored formula is empty or contains only comments")
    code = [text for kind, text in parts if kind == "code"]
    if any(ENTITY.fullmatch(text) for text in code):
        issues.append("XML-escaped entity found in executable code; obtain decoded formula text")
    for index in range(len(parts) - 3):
        sequence = parts[index:index + 4]
        if (sequence[0][0] == sequence[2][0] == "identifier"
                and sequence[0][1].casefold() == sequence[2][1].casefold() == "[parameters]"
                and sequence[1] == sequence[3] == ("code", ".")):
            issues.append("double-qualified parameter reference found")
            break
    stack: list[str] = []
    for token in code:
        if token in ("(", "{"):
            stack.append(token)
        elif token in (")", "}"):
            if not stack or stack.pop() != {')': '(', '}': '{'}[token]:
                issues.append("unbalanced parentheses or LOD braces")
                break
    else:
        if stack:
            issues.append("unbalanced parentheses or LOD braces")
    present = {text.upper() for text in code}
    for operator in expected_operators:
        if operator.upper() not in OPERATORS:
            issues.append(f"unsupported expected operator: {operator}")
        elif operator.upper() not in present:
            issues.append(f"missing expected executable operator: {operator}")
    normalized = " ".join(canonical_tokens(parts))
    matches = None
    if expected is not None:
        expected_parts, expected_issues = scan(expected)
        if expected_issues or not expected_parts:
            issues.append("intended formula is empty or lexically incomplete")
        else:
            matches = canonical_tokens(parts) == canonical_tokens(expected_parts)
            if not matches:
                issues.append("stored formula differs from intended formula")
    return {"ok": not issues, "issues": issues, "normalized": normalized,
            "matches_expected": matches, "scope": "lexical_transport_only", "checker_version": VERSION}


def read_text(path: str | None) -> str:
    return Path(path).read_text(encoding="utf-8-sig") if path else sys.stdin.read()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    normalizer = commands.add_parser("normalize", help="canonical tokens for comparison, not authoring")
    normalizer.add_argument("--file", help="UTF-8 formula file; stdin when omitted")
    checker = commands.add_parser("check", help="JSON transport checks; not Tableau syntax validation")
    checker.add_argument("--file", help="stored formula file; stdin when omitted")
    checker.add_argument("--expect-operator", action="append", default=[], choices=OPERATORS)
    checker.add_argument("--expected-file", help="original intended formula to compare with stored text")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        formula = read_text(args.file)
        if args.command == "normalize":
            print(normalize(formula))
            return 0
        expected = read_text(args.expected_file) if args.expected_file else None
        result = check_stored_formula(formula, args.expect_operator, expected)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["ok"] else 1
    except (OSError, UnicodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "issues": [str(exc)], "scope": "lexical_transport_only"}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
