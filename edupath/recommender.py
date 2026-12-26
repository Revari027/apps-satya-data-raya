import pandas as pd
from .config import PASS, LEVELS, STATUS


def chains(topics):
    parents = dict(zip(topics.topic_id, topics.prerequisite_id))
    paths = {}
    for key in parents:
        path = []
        p = parents[key]
        while pd.notna(p) and p:
            if p == key or p in path:
                raise ValueError("Siklus dalam prasyarat topik.")
            if p not in parents:
                raise ValueError("Prasyarat belum terdaftar.")
            path.append(p)
            p = parents[p]
        paths[key] = path
    return paths


def recommend(mastery, topics, materials):
    paths = chains(topics)
    parents = set(topics.prerequisite_id.dropna())
    catalog = {(m.topic_id, m.level): m for m in
               materials.sort_values("material_id", ascending=False).itertuples()}
    output = []
    for sid, frame in mastery.groupby("student_id"):
        scores = frame.set_index("topic_id").mastery.to_dict()
        for row in frame.to_dict("records"):
            tid, value = row["topic_id"], row["mastery"]
            rank = STATUS.index(row["status"])
            blocked = [p for p in reversed(paths[tid]) if pd.isna(scores.get(p)) or scores[p] < PASS]
            dependency = 100 if tid in parents else 0
            priority = None if rank == 3 else .8 * (100 - value) + .2 * dependency
            state = "Asesmen diagnostik" if rank == 3 else "Tertunda" if blocked else "Aktif"
            material = catalog.get((tid, LEVELS[rank])) if rank < 3 else None
            reason = ("Belum ada evaluasi dalam periode ini." if rank == 3 else
                      f"Penguasaan {value:.2f} dari {row['count']} evaluasi. "
                      f"Prioritas = 0,8 × {100-value:.2f} + 0,2 × {dependency}.")
            output.append(dict(**row, rank=rank, priority=priority, state=state,
                               prerequisite="Pelajari " + ", ".join(blocked) if blocked else "Terpenuhi",
                               reason=reason, material_id=getattr(material, "material_id", None),
                               material=getattr(material, "title", "Lakukan asesmen" if rank == 3 else "Materi belum tersedia"),
                               **{f: getattr(material, f, None) for f in
                                  ("duration_min", "goal", "content", "exercise", "target")}))
    return pd.DataFrame(output).sort_values(["student_id","rank","priority","topic_id"],
            ascending=[True, True, False, True]).drop(columns="rank") if output else pd.DataFrame()
