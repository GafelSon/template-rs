#!/usr/bin/python
# Copyright 2025 Soheil F. <@gafelson>
# Distributed under the terms of the GNU General Public License v2 or later

import subprocess
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class Commit:
    author: str
    date: str
    message: str
    files: List[str]


def parse():
    git_output = subprocess.run(
        ["git", "log", "--summary", "--stat", "--no-merges", "--date=short"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout

    commits = [parse_commit_block(block) for block in git_output.split("commit ")[1:]]

    valid_commits = [c for c in commits if c]
    entries = [format_commit_entry(c) for c in valid_commits]
    write_changelog(entries)


def parse_commit_block(block: str) -> Optional[Commit]:
    lines = block.strip().split("\n")

    author_lines = [l for l in lines if l.startswith("Author:")]
    date_lines = [l for l in lines if l.startswith("Date:")]

    if not author_lines or not date_lines:
        return None

    author = author_lines[0].split(": ", 1)[1].strip()
    date = date_lines[0].split(":   ", 1)[1].strip()

    message_lines = [
        l.strip()
        for l in lines
        if (
            l.startswith("    ")
            and not l.strip().startswith("git-svn-id:")
            and "Signed-off-by" not in l
            and l.strip()
        )
    ]
    message = " ".join(message_lines)

    files_idx = next(
        (i for i, l in enumerate(lines) if "files changed" in l), len(lines)
    )

    file_lines = [
        l
        for l in lines[:files_idx]
        if " | " in l and not l.startswith(("Author:", "Date:"))
    ]

    files = [l.split(" | ")[0].strip() for l in file_lines]

    return Commit(author=author, date=date, message=message, files=files)


def format_commit_entry(commit: Commit) -> Dict:
    author_line = f"{commit.date}  {commit.author}"
    files_str = ", ".join(commit.files)
    commit_line = f"* {files_str}: {commit.message}"

    return {
        "author_line": author_line,
        "commit_text": wrap_text(commit_line, 78, "  "),
        "date": commit.date,
        "author": commit.author,
    }


def wrap_text(text: str, width: int, indent: str = "") -> str:
    if len(text) <= width:
        return f"{indent}{text}"

    words = text.split()
    lines = []
    current = ""

    for word in words:
        test_line = f"{current} {word}" if current else word
        if len(test_line) <= width:
            current = test_line
        else:
            if current:
                lines.append(f"{indent}{current}")
            current = word

    if current:
        lines.append(f"{indent}{current}")

    return "\n".join(lines)


def write_changelog(entries: List[Dict]):
    with open("ChangeLog", "w") as f:
        prev_line = ""

        for entry in entries:
            author_line = entry["author_line"]

            if not prev_line:
                f.write(f"{author_line}\n")
            elif author_line != prev_line:
                f.write(f"\n{author_line}\n")

            f.write(f"{entry['commit_text']}\n")
            prev_line = author_line


if __name__ == "__main__":
    parse()
