"""
Chain Multiple Left Joins on Lookup Tables

Category: joins
Tags: join, left-join, star-schema, chaining
Status: collected

Enriches a fact DataFrame by chaining multiple left joins against reference tables.
"""

full_log = logs_and_channels.join(cd_category, "CategoryID", how="left").join(
    cd_program_class, "ProgramClassID", how="left"
)
