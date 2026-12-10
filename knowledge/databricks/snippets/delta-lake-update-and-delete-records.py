"""
Delta Lake Update and Delete Records

Category: delta-lake
Tags: delta-lake, update, delete, dml
Status: collected

Performs ACID row-level updates and deletes on a Delta Lake table via DeltaTable API.
"""

from delta.tables import DeltaTable

deltaTable = DeltaTable.forPath(spark, "/tmp/loans_delta")
deltaTable.update("addr_state = 'OR'", {"addr_state": "'WA'"})
deltaTable.delete("funded_amnt >= paid_amnt")
