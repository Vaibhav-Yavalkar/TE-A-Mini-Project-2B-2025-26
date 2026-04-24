import pandas as pd
import re

INPUT = "final_legal_dataset.csv"
OUTPUT = "final_legal_dataset_completed.csv"

# =========================
# LOAD DATA
# =========================
df = pd.read_csv(INPUT, encoding="latin1")

# Ensure safe text column
df["judgment_text"] = df["judgment_text"].fillna("").astype(str)

# =========================
# YEAR EXTRACTION
# =========================
def extract_year(text):
    match = re.search(r"(19|20)\d{2}", text)
    return match.group(0) if match else "Unknown"

# =========================
# DECISION OUTCOME
# =========================
def extract_decision(text):
    text_lower = text.lower()

    if "appeal dismissed" in text_lower or "petition dismissed" in text_lower:
        return "Dismissed"
    if "appeal allowed" in text_lower or "petition allowed" in text_lower:
        return "Allowed"
    if "partly allowed" in text_lower:
        return "Partly Allowed"
    if "disposed of" in text_lower:
        return "Disposed"
    return "Other"

# =========================
# PETITIONER / RESPONDENT
# =========================
def extract_parties(text):
    top_text = text[:1500]

    petitioner = ""
    respondent = ""

    match = re.search(r"(.+?)\s+v\.?\s+(.+)", top_text, re.IGNORECASE)
    if match:
        petitioner = match.group(1).strip()
        respondent = match.group(2).strip()

    return petitioner[:120], respondent[:120]

# =========================
# CASE SUMMARY
# =========================
def extract_summary(text):
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return " ".join(sentences[:3])

# =========================
# KEY ISSUES
# =========================
def extract_key_issues(text):
    sentences = re.split(r'(?<=[.!?])\s+', text)
    issues = [
        s for s in sentences
        if any(word in s.lower() for word in ["issue", "whether", "question before", "consideration"])
    ]
    return " ".join(issues[:3])

# =========================
# LAW SECTIONS EXTRACTION
# =========================
def extract_law_sections(text):
    sections = re.findall(
        r"(Section\s+\d+[A-Za-z]*|Sec\.?\s+\d+[A-Za-z]*|Article\s+\d+|Order\s+\d+\s+Rule\s+\d+)",
        text,
        re.IGNORECASE
    )
    sections = list(set(sections))  # remove duplicates
    return ", ".join(sections[:10])  # limit to 10 sections

# =========================
# APPLY EXTRACTIONS
# =========================

df["judgment_year"] = df["judgment_text"].apply(extract_year)
df["decision_outcome"] = df["judgment_text"].apply(extract_decision)

df[["petitioner", "respondent"]] = df["judgment_text"].apply(
    lambda x: pd.Series(extract_parties(x))
)

df["case_summary"] = df["judgment_text"].apply(extract_summary)
df["key_issues"] = df["judgment_text"].apply(extract_key_issues)

df["law_sections"] = df["judgment_text"].apply(extract_law_sections)

df["text_length"] = df["judgment_text"].str.len()
df["citation_count"] = df["judgment_text"].str.lower().str.count(" v. ")

# =========================
# SAVE OUTPUT
# =========================

df.to_csv(OUTPUT, index=False)

print("\n✅ Dataset Completed Successfully")
print("Total Rows:", len(df))