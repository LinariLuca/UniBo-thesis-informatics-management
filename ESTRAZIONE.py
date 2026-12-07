"""
Extract data from Git repositories and write one JSON file per repository.

Input : a text file with one repository URL per line, a name for the output folder and a filter word.
Output: <folder>/<repository name>.json with the commits that touch a file whose name contains the filter
        (for example "readme").

Usage : python ESTRAZIONE.py test.txt output readme [--yes]
        (without arguments the program asks for them)
"""

import argparse
import json
import os
import shutil
import sys
from datetime import datetime

import requests
from pydriller import Repository

REQUEST_TIMEOUT = 15  # seconds: a dead server must not block the whole run


def analyze_repository(location, filter_name):
    """Walk the history ONCE and return the dictionary that becomes the JSON file.

    `location` is a repository URL (or a local path). Returns None for a repository without commits.
    """
    filter_name = filter_name.lower()  # file names are compared in lower case
    dates, authors = [], []
    selected_commits, selected_authors = [], []

    for number, commit in enumerate(Repository(location).traverse_commits(), start=1):
        # Only the day is kept: the thesis analysis works with days, not with hours.
        dates.append(datetime.strptime(str(commit.committer_date)[0:10], "%Y-%m-%d"))
        authors.append(commit.author.email)

        # A commit is "selected" if at least one of its files matches the filter (counted once per commit).
        if any(filter_name in modified.filename.lower() for modified in commit.modified_files):
            selected_authors.append(commit.author.email)
            selected_commits.append({
                "hash": str(commit.hash),
                "author_email": str(commit.author.email),
                "timestamp": str(commit.committer_date),
                "message": str(commit.msg),
                "number_modified_files": len(commit.modified_files),
                "progressive_commit_number": number,
            })

    if not dates:
        return None
    unique_authors = list(dict.fromkeys(authors))  # keeps the order, drops duplicates
    return {
        "project": location.rstrip("/").split("/")[-1],
        "url": location,
        "number_of_commits": len(dates),
        "first-commit-timestamp": str(min(dates)),
        "last-commit-timestamp": str(max(dates)),
        "number_of_authors": len(unique_authors),
        "list_of_author_emails": unique_authors,
        "number_of_author_selected": len(set(selected_authors)),
        "number_of_SELECTED_commits": len(selected_commits),
        "SELECTED_commits": selected_commits,
    }


def prepare_folder(folder_name, assume_yes):
    """Create the output folder. An existing folder is deleted ONLY after the user confirms."""
    if os.path.isdir(folder_name):
        if not assume_yes:
            try:
                answer = input(f"The folder '{folder_name}' already exists and will be deleted. Continue? (y/n) ")
            except EOFError:
                answer = "n"
            if answer.strip().lower() not in ("y", "yes"):
                print("Nothing has been deleted. Choose another folder name.")
                sys.exit(1)
        shutil.rmtree(folder_name)
    os.makedirs(folder_name)


def extraction(file_name, folder_name, filter_name, assume_yes=False):
    """For every URL in `file_name` that answers, write <folder_name>/<project>.json."""
    if not os.path.isfile(file_name):
        print("The file does not exist, I cannot continue")
        sys.exit(1)
    with open(file_name, encoding="utf-8") as file:
        urls = [line.strip() for line in file if line.strip()]  # skip blank lines

    prepare_folder(folder_name, assume_yes)
    done, failed = 0, 0
    for url in urls:
        try:
            status = requests.get(url, timeout=REQUEST_TIMEOUT).status_code
            if status != 200:
                print(url, "--> status code", status)
                failed += 1
                continue
            data = analyze_repository(url, filter_name)
        except Exception as error:  # one broken repository must not stop the others
            print(url, "--> error:", error)
            failed += 1
            continue
        if data is None:
            print(url, "--> no commits, skipped")
            failed += 1
            continue
        with open(os.path.join(folder_name, data["project"] + ".json"), "w", encoding="utf-8") as out:
            json.dump(data, out, indent=4)
        print(url, "--> OK")
        done += 1

    print(f"\nRepositories read: {len(urls)} | JSON files created: {done} | skipped or failed: {failed}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", nargs="?", help="text file with one repository URL per line")
    parser.add_argument("folder", nargs="?", help="output folder")
    parser.add_argument("filter", nargs="?", help="word to look for inside file names, for example readme")
    parser.add_argument("--yes", action="store_true", help="do not ask before deleting an existing output folder")
    args = parser.parse_args()
    if not (args.file and args.folder and args.filter):
        print("Arguments not given on the command line: interactive mode")
        args.file = input("File name: ")
        args.folder = input("Output folder name: ")
        args.filter = input("Word to look for inside file names: ")
    extraction(args.file, args.folder, args.filter, args.yes)


if __name__ == "__main__":
    main()
