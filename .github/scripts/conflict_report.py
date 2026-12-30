#!/usr/bin/env python3
"""
Reusable GitHub Actions Merge Diagnostic Engine.

Checks:
1. Source and target branch compatibility.
2. Merge conflicts.
3. Conflicting file locations.
4. Standard conflict marker sections.
5. Rename/delete/binary conflicts.
6. Optional test and build commands.

All merge operations take place in a temporary Git worktree.
No merge commit is ever created in the actual repository.
"""

import argparse
import os
import shlex
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def execute(command, cwd=None, shell=False, timeout=600):
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            shell=shell,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=timeout,
        )
        return result.returncode, result.stdout
    except subprocess.TimeoutExpired as error:
        output = error.stdout or ""
        if isinstance(output, bytes):
            output = output.decode(errors="replace")
        return 124, str(output) + "\nCommand timed out."
    except OSError as error:
        return 1, str(error)


def git(*args, cwd=None):
    return execute(["git", *args], cwd=cwd)


def write_report(path, sections):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(
        "\n".join(sections) + "\n",
        encoding="utf-8",
    )


def get_unmerged_files(worktree):
    code, output = git(
        "diff", "--name-only", "--diff-filter=U", "-z", cwd=worktree
    )
    if code != 0:
        return []
    return [item for item in output.split("\0") if item]


def get_file_category(filename):
    extension = Path(filename).suffix.lower()
    categories = {
        ".py":   "Python",
        ".js":   "JavaScript",
        ".jsx":  "React JavaScript",
        ".ts":   "TypeScript",
        ".tsx":  "React TypeScript",
        ".dart": "Flutter / Dart",
        ".java": "Java",
        ".kt":   "Kotlin",
        ".cs":   "C#",
        ".json": "JSON",
        ".yaml": "YAML",
        ".yml":  "YAML",
        ".md":   "Markdown",
        ".sql":  "SQL",
        ".html": "HTML",
        ".css":  "CSS",
        ".scss": "SCSS",
        ".sh":   "Shell",
        ".xml":  "XML",
        ".toml": "TOML",
        ".env":  "Environment configuration",
    }
    return categories.get(extension, "General project file")


def get_conflict_sections(filename, worktree):
    path = Path(worktree) / filename
    if not path.exists() or not path.is_file():
        return []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []

    sections = []
    index = 0
    while index < len(lines):
        if not lines[index].startswith("<<<<<<<"):
            index += 1
            continue
        start = index
        separator = None
        end = None
        index += 1
        while index < len(lines):
            if lines[index].startswith("======="):
                separator = index
            elif lines[index].startswith(">>>>>>>"):
                end = index
                break
            index += 1
        if separator is not None and end is not None:
            sections.append(
                {
                    "start": start + 1,
                    "end": end + 1,
                    "ours": lines[start + 1 : separator],
                    "theirs": lines[separator + 1 : end],
                    "ours_label": lines[start],
                    "theirs_label": lines[end],
                }
            )
        index += 1
    return sections


def get_file_changes(filename, source, base, repository):
    """Retrieve original source and target versions for side-by-side display."""
    output = []
    for label, revision in [("SOURCE BRANCH", source), ("TARGET BRANCH", base)]:
        code, content = git("show", f"{revision}:{filename}", cwd=repository)
        output.extend(
            [
                f"### {label}",
                "",
                "```text",
                content[:4000] if code == 0 else "[File does not exist in this branch]",
                "```",
                "",
            ]
        )
    return output


def build_conflict_report(source, base, files, worktree, repository, output_path):
    report = [
        "# Git Merge Conflict Diagnostic Report",
        "",
        f"**Generated:** {datetime.now(timezone.utc).isoformat()}",
        f"**Repository:** `{os.environ.get('GITHUB_REPOSITORY', 'Local')}`",
        f"**Source branch:** `{source}`",
        f"**Target branch:** `{base}`",
        f"**Conflicting files:** {len(files)}",
        "",
        "## Pipeline result: FAILED",
        "",
        "The source branch cannot currently be merged cleanly into the target branch.",
        "",
        "Git has identified the following conflicts.",
        "",
        "## Conflict summary",
        "",
    ]

    for index, filename in enumerate(files, start=1):
        sections = get_conflict_sections(filename, worktree)
        report.extend(
            [
                f"### {index}. `{filename}`",
                "",
                f"**File category:** {get_file_category(filename)}",
                "",
            ]
        )

        if not sections:
            report.extend(
                [
                    "**Conflict type:** Structural or non-text conflict.",
                    "",
                    "Git reports that this file is unmerged, but no standard text conflict "
                    "markers were found.",
                    "",
                    "**Possible causes:**",
                    "- Both branches modified the same binary file.",
                    "- One branch deleted a file while the other modified it.",
                    "- Both branches renamed the same file differently.",
                    "- The file has another Git index-level conflict.",
                    "",
                    "**Recommended action:**",
                    "Compare the source and target versions and decide which file state "
                    "should be retained.",
                    "",
                ]
            )
            report.extend(
                get_file_changes(
                    filename, f"origin/{source}", f"origin/{base}", repository
                )
            )
            continue

        for section_number, section in enumerate(sections, start=1):
            report.extend(
                [
                    f"#### Conflict section {section_number}",
                    "",
                    f"**Affected lines:** {section['start']}-{section['end']}",
                    "",
                    f"**Current-side marker:** `{section['ours_label']}`",
                    "",
                    "**Current-side code:**",
                    "",
                    "```text",
                    *section["ours"][:100],
                    "```",
                    "",
                    f"**Incoming-side marker:** `{section['theirs_label']}`",
                    "",
                    "**Incoming code:**",
                    "",
                    "```text",
                    *section["theirs"][:100],
                    "```",
                    "",
                    "**What needs to be fixed:**",
                    "",
                    "1. Examine both implementations.",
                    "2. Identify functionality that must be preserved.",
                    "3. Combine compatible changes.",
                    "4. Resolve incompatible implementations.",
                    "5. Remove Git conflict markers.",
                    "6. Run the relevant tests.",
                    "",
                ]
            )
        report.extend(
            get_file_changes(
                filename, f"origin/{source}", f"origin/{base}", repository
            )
        )

    report.extend(
        [
            "## Resolution instructions",
            "",
            f"1. Checkout `{source}`.",
            "2. Fetch the latest target branch.",
            f"3. Merge `{base}` into `{source}`.",
            "4. Resolve the listed conflicts.",
            "5. Run the project tests.",
            "6. Commit the resolution.",
            "7. Push the updated feature branch.",
            "",
            "## Important",
            "",
            "This report identifies technical conflicts and provides the competing code "
            "versions. It cannot determine the correct business logic automatically.",
            "",
            "No merge commit was created by this diagnostic engine.",
        ]
    )
    write_report(output_path, report)


def build_success_report(source, base, output_path):
    report = [
        "# Git Merge Validation Report",
        "",
        f"**Generated:** {datetime.now(timezone.utc).isoformat()}",
        f"**Source:** `{source}`",
        f"**Target:** `{base}`",
        "",
        "## Pipeline result: SUCCESS",
        "",
        "The feature branch can be merged cleanly into the target.",
        "",
        "No merge conflicts were detected.",
        "",
        "The merge was tested in a temporary worktree.",
        "",
        "No merge commit was created by this diagnostic engine.",
    ]
    write_report(output_path, report)


def build_failure_report(source, base, title, output, output_path):
    report = [
        "# Git CI/CD Validation Failure",
        "",
        f"**Generated:** {datetime.now(timezone.utc).isoformat()}",
        f"**Source:** `{source}`",
        f"**Target:** `{base}`",
        "",
        f"## {title}",
        "",
        "The validation pipeline failed.",
        "",
        "## Diagnostic output",
        "",
        "```text",
        output[-12000:],
        "```",
        "",
        "## Recommended next steps",
        "",
        "1. Review the error output.",
        "2. Correct the identified problem.",
        "3. Run the relevant checks locally.",
        "4. Push the corrected changes.",
    ]
    write_report(output_path, report)


def main():
    parser = argparse.ArgumentParser(
        description="Reusable Git merge diagnostic engine"
    )
    parser.add_argument("--source", required=True)
    parser.add_argument("--base", default="main")
    parser.add_argument("--test-command", default="")
    parser.add_argument("--report", default="conflict-report.md")
    args = parser.parse_args()

    source = args.source
    base = args.base
    repository = os.getcwd()
    output_path = args.report

    print("=" * 60)
    print("FEATURE TO MAIN VALIDATION")
    print("=" * 60)
    print(f"Source: {source}")
    print(f"Target: {base}")

    if source == base:
        build_failure_report(
            source,
            base,
            "Invalid branch configuration",
            "Source and target branches cannot be identical.",
            output_path,
        )
        return 1

    for revision in [f"origin/{source}", f"origin/{base}"]:
        code, output = git("rev-parse", "--verify", revision, cwd=repository)
        if code != 0:
            build_failure_report(
                source, base, "Branch not found", output, output_path
            )
            return 1

    temporary_directory = tempfile.mkdtemp(prefix="feature-merge-validation-")
    worktree = os.path.join(temporary_directory, "worktree")
    worktree_added = False
    result = 1

    try:
        code, output = git(
            "worktree",
            "add",
            "--detach",
            worktree,
            f"origin/{source}",
            cwd=repository,
        )
        if code != 0:
            build_failure_report(
                source,
                base,
                "Could not create temporary worktree",
                output,
                output_path,
            )
            return 1
        worktree_added = True

        print("\nChecking merge compatibility...")
        code, output = git(
            "merge", "--no-commit", "--no-ff", f"origin/{base}", cwd=worktree
        )

        if code != 0:
            files = get_unmerged_files(worktree)
            if files:
                print("\nMerge conflicts detected.")
                build_conflict_report(
                    source, base, files, worktree, repository, output_path
                )
                for filename in files:
                    print(f"CONFLICT: {filename}")
            else:
                build_failure_report(
                    source, base, "Git merge operation failed", output, output_path
                )
            return 1

        print("Merge compatibility: PASSED")

        if args.test_command:
            print("\nRunning configured test command...")
            test_code, test_output = execute(
                args.test_command, cwd=worktree, shell=True, timeout=1800
            )
            print(test_output)
            if test_code != 0:
                build_failure_report(
                    source,
                    base,
                    "Test or build command failed",
                    test_output,
                    output_path,
                )
                return 1
            print("Tests: PASSED")
        else:
            print("\nRunning default Git validation...")
            check_code, check_output = git("diff", "--check", cwd=worktree)
            if check_code != 0:
                build_failure_report(
                    source,
                    base,
                    "Git whitespace validation failed",
                    check_output,
                    output_path,
                )
                return 1

        build_success_report(source, base, output_path)
        print("\nVALIDATION SUCCESSFUL")
        result = 0

    finally:
        if worktree_added:
            git("merge", "--abort", cwd=worktree)
            git("worktree", "remove", "--force", worktree, cwd=repository)
            git("worktree", "prune", cwd=repository)
        import shutil
        shutil.rmtree(temporary_directory, ignore_errors=True)

    return result


if __name__ == "__main__":
    sys.exit(main())
