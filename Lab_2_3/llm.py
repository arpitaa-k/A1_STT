from pydriller import Repository
import csv
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

repo_path = r"C:\Users\arpit\jinja"   
output_csv = "diff_analysis.csv"

bug_keywords = ["fix", "bug", "issue", "error", "patch", "fixes", "fixed", "improved", "changes", "changed", "improvements", "removed"]

#CommitPredictorT5 (base model)
base_model = "mamiksik/CommitPredictorT5"
tokenizer = AutoTokenizer.from_pretrained(base_model)
model = AutoModelForSeq2SeqLM.from_pretrained(base_model)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)
print(f"Using device: {device}")

def generate_commit_message(diff_text: str) -> str:
    """Generates commit message from diff using LLM"""
    if not diff_text.strip():
        return "No diff to analyze"
    try:
        inputs = tokenizer(diff_text,
                           return_tensors="pt",
                           truncation=True,
                           max_length=512).to(device)

        outputs = model.generate(**inputs,
                                 max_length=64,
                                 num_beams=4,
                                 early_stopping=True)
        return tokenizer.decode(outputs[0], skip_special_tokens=True)
    except Exception as e:
        return f"[Error: {e}]"


# Alternate Rectifier Model 

rectifier_model_name = "JetBrains-Research/cmg-codet5-without-history"
rect_tokenizer = AutoTokenizer.from_pretrained(rectifier_model_name)
rect_model = AutoModelForSeq2SeqLM.from_pretrained(rectifier_model_name).to(device)

def rectify_with_cmg(filename, diff_text, original_msg, llm_msg, history=""):
    prompt = (
        f"Filename: {filename}\nHistory: {history}\nDiff:\n{diff_text}\n\n"
        f"Dev message: {original_msg}\nLLM message: {llm_msg}\n\n"
        "Generate a concise commit message for this file:"
    )
    inputs = rect_tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024).to(device)
    out = rect_model.generate(**inputs, max_new_tokens=64, num_beams=4)
    return rect_tokenizer.decode(out[0], skip_special_tokens=True)

# Main loop over the repo 
with open(output_csv, mode="w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Hash", "Message", "Filename",
        "Source Code (before)", "Source Code (current)",
        "Diff", "LLM Inference (fix type)", "Rectified Message"
    ])

    print("processing")

    for commit in Repository(repo_path).traverse_commits():
        if any(kw in commit.msg.lower() for kw in bug_keywords):
            for mod in commit.modified_files:
                filename = mod.new_path or mod.old_path or "[unknown file]"
                diff_text = mod.diff or ""
                before_code = mod.source_code_before or ""
                after_code = mod.source_code or ""

                llm_msg = generate_commit_message(diff_text)
                rect_msg = rectify_with_cmg(
                        filename,
                        diff_text,          # correct diff goes here
                        commit.msg,         # developer message
                        llm_msg             # LLM commit prediction
                    )


                writer.writerow([
                    commit.hash,
                    commit.msg,
                    filename,
                    before_code,
                    after_code,
                    diff_text,
                    llm_msg,
                    rect_msg
                ])

print(f"Results saved to {output_csv}")
