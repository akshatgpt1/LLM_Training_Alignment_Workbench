def validate_example(instruction, response_a, response_b):
    problems = []
    if len((instruction or "").strip()) < 10:
        problems.append("instruction should contain at least 10 characters")
    if len((response_a or "").strip()) < 30:
        problems.append("candidate A should contain at least 30 characters")
    if len((response_b or "").strip()) < 30:
        problems.append("candidate B should contain at least 30 characters")
    if (response_a or "").strip() == (response_b or "").strip():
        problems.append("candidate responses are identical")
    return problems

def annotation_summary():
    from .db import connect
    with connect() as con:
        rows = con.execute("""
        SELECT example_id, response_label, accuracy, instruction_following, completeness, clarity
        FROM annotations ORDER BY example_id, response_label
        """).fetchall()
    return [dict(r) for r in rows]
