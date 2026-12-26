import pandas as pd
from .config import PASS, HIGH, STATUS


def classify(value):
    if pd.isna(value):
        return STATUS[3]
    return STATUS[0 if value < PASS else 1 if value < HIGH else 2]


def filtered(evals, students, start, end):
    return evals.loc[evals.student_id.isin(students) &
                     evals.evaluated_on.between(str(start), str(end))].copy()


def normalize_scores(evals):
    return evals.assign(normalized_score=evals.score.astype(float) / evals.max_score.astype(float) * 100)


def calculate_mastery(normalized, students, topics):
    pairs = students.merge(topics[["topic_id", "title"]], how="cross")
    grouped = normalized.groupby(["student_id", "topic_id"]).normalized_score.agg(
        mastery="mean", count="size").reset_index()
    result = pairs.merge(grouped, on=["student_id", "topic_id"], how="left")
    result["count"] = result["count"].fillna(0).astype(int)
    result["status"] = result.mastery.map(classify)
    result["evidence"] = result["count"].map(lambda n: "Belum ada" if n == 0 else "Bukti terbatas" if n == 1 else "Tersedia")
    return result


def class_summary(mastery):
    return mastery.groupby(["topic_id", "title"], as_index=False).agg(
        mastery=("mastery", "mean"), students=("mastery", "count"))
