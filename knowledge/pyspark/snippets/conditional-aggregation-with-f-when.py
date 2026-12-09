"""
Conditional Aggregation with F.when

Category: aggregations
Tags: groupby, agg, when, otherwise
Status: collected

Computes conditional sums inside agg() using F.when and F.otherwise.
"""

answer = (
    full_log.groupby("LogIdentifierID")
    .agg(
        F.sum(
            F.when(
                F.trim(F.col("ProgramClassCD")).isin(["COM", "PRC", "PGI"]),
                F.col("duration_seconds"),
            ).otherwise(0)
        ).alias("duration_commercial"),
        F.sum("duration_seconds").alias("duration_total"),
    )
    .withColumn("commercial_ratio", F.col("duration_commercial") / F.col("duration_total"))
)
