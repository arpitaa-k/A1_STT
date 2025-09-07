from pydriller import Repository
import csv

repo_path = r"C:\Users\arpit\jinja\.git"
output_csv = "commits_keywords.csv"

bug_keywords = ["fix", "bug", "issue", "error", "patch", "fixes", "fixed", "improved", "changes", "changed", "improvements", "removed"]

with open(output_csv, mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["Hash", "Message", "Hashes of parents", "Is a merge commit?", "List of modified files"])

    for commit in Repository(repo_path).traverse_commits():

        if any(keyword in commit.msg.lower() for keyword in bug_keywords):
            parents = [p for p in commit.parents]
            is_merge = len(parents) > 1
            md_files = [mod.filename for mod in commit.modified_files]

            writer.writerow([
                commit.hash,
                commit.msg,
                "; ".join(parents),
                is_merge,
                "; ".join(md_files)
            ])


print(f"Commits saved to {output_csv}")