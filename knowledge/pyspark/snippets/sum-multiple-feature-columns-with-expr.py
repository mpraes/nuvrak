"""
Sum Multiple Feature Columns with expr

Category: transformations
Tags: expr, withColumn, scoring, record-linkage
Status: collected

Dynamically sums a list of numeric feature columns into a single score column using expr().
"""

from pyspark.sql.functions import expr

good_features = ["cmp_lname_c1", "cmp_plz", "cmp_by", "cmp_bd", "cmp_bm"]
sum_expression = " + ".join(good_features)
scored = parsed.fillna(0, subset=good_features).withColumn("score", expr(sum_expression))
