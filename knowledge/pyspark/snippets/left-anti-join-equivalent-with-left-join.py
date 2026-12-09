"""
Left Anti-Join Equivalent with Left Join

Category: joins
Tags: join, left, anti-join, isnull
Status: collected

Finds unmatched left records using a left join and filtering where the right key is null.
"""

unmatched = (
    left.join(right, how="left", on=left["my_column"] == right["my_column"])
    .where(right["my_column"].isnull())
    .select(left["my_column"])
)
