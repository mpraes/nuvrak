"""
GraphFrames Motif Finding Query

Category: transformations
Tags: graphframes, motif, graphs, dsl
Status: collected

Finds bidirectional vertex relationships in a graph using GraphFrames motif DSL.
"""

bidirectional = graph.find("(a)-[e1]->(b); (b)-[e2]->(a)")
