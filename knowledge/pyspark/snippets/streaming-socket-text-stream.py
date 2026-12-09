"""
Streaming Socket Text Stream

Category: transformations
Tags: streaming, dstream, socket
Status: collected

Connects to a TCP source for real-time micro-batch stream processing.
"""

ssc = StreamingContext(sc, batchDuration)
lines = ssc.socketTextStream(host, port)
ssc.start()
ssc.awaitTermination()
