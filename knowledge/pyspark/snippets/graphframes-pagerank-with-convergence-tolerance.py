"""
GraphFrames PageRank with Convergence Tolerance

Category: transformations
Tags: graphframes, pagerank, tolerance, graphs
Status: collected

Runs PageRank until convergence threshold tol is met and sorts vertices by descending rank.
"""

page_rank = (
    graph.pageRank(resetProbability=0.15, tol=0.01)
    .vertices
    .sort("pagerank", ascending=False)
)
page_rank.select("id", "pagerank").show(5, truncate=False)
