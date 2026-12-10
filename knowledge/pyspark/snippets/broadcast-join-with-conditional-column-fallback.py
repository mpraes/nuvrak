"""
Broadcast Join with Conditional Column Fallback

Category: joins
Tags: broadcast, join, when, otherwise
Status: collected

Broadcasts a small alias lookup table and replaces missing canonical IDs with when/otherwise.
"""

from pyspark.sql.functions import broadcast, when, col

train_data = user_artist_df.join(broadcast(artist_alias), "artist", how="left")
train_data = train_data.withColumn(
    "artist", when(col("alias").isNull(), col("artist")).otherwise(col("alias"))
).drop("alias")
