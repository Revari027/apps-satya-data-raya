def export_csv(frame):
    safe = frame.copy()
    for col in safe.select_dtypes(include=["object", "string"]):
        safe[col] = safe[col].map(lambda x: "'" + x if isinstance(x, str) and
                                  x.startswith(("=", "+", "-", "@", "\t", "\r")) else x)
    return safe.to_csv(index=False).encode("utf-8-sig")
