from pydriller import Repository
import pandas as pd
import os

def safe(text: str) -> str: #for making csv file better 
    if text is None:
        return ""
    return str(text).replace("\n", "\\n").replace("\r", "\\r")

def analyze_repo(repo_path, output_csv):
    print(f"Analyzing repository: {os.path.basename(repo_path)}")

    # Creating dataframe
    df = pd.DataFrame(columns=[
        'old_file_path', 'new_file_path', 'commit_SHA',
        'parent_commit_SHA', 'commit_message', 'diff_myers', 'diff_hist'
    ])

    # Myers diffs 
    for commit in Repository(repo_path, skip_whitespaces=True, only_no_merge=True, order='reverse').traverse_commits():
        if not commit.parents:
            continue

        parent_sha = commit.parents[0]
        for mf in commit.modified_files:
            df.loc[len(df)] = [
                safe(mf.old_path),
                safe(mf.new_path),
                commit.hash[:7],
                parent_sha[:7],
                safe(commit.msg),
                safe(mf.diff_parsed),  # Myers diff
                ""                     # for hist
            ]

    # Histogram diffs 
    for commit in Repository(repo_path, histogram_diff=True, skip_whitespaces=True,
                             only_no_merge=True, order='reverse').traverse_commits():
        if not commit.parents:
            continue

        for mf in commit.modified_files:
            if mf.old_path and mf.new_path:
                diff_hist = safe(mf.diff_parsed)
                df.loc[
                    (df['old_file_path'] == mf.old_path) &
                    (df['new_file_path'] == mf.new_path) &
                    (df['commit_SHA'] == commit.hash[:7]),
                    'diff_hist'
                ] = diff_hist

    # Save results
    df.to_csv(output_csv, index=False, encoding="utf-8")
    print(f"Data saved to {output_csv}")


# Runing on the three repos
base_path = r"C:\Users\arpit\cs202_demo"
repositories = [
    (os.path.join(base_path, "ultralytics"), "ultralytics_diff_data.csv"),
    (os.path.join(base_path, "github-readme-stats"), "github_readme_stats_diff_data.csv"),
    (os.path.join(base_path, "butterknife"), "butterknife_diff_data.csv")
]

for path, csv_file in repositories:
    analyze_repo(path, csv_file)
