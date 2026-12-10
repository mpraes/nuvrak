"""
GraphFrames Build Graph and Run PageRank

Category: transformations
Tags: graphframes, pagerank, graphs
Status: collected

Constructs a GraphFrame from vertex and edge DataFrames and runs PageRank.
"""

from graphframes import GraphFrame

graph = GraphFrame(vertices, edges)
pageranks = graph.pageRank(resetProbability=0.01, maxIter=20)
pageranks.vertices.select("id", "pagerank").show()
