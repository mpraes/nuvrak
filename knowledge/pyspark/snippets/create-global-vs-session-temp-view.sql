/*
Create Global vs Session Temp View

Category: dataframe
Tags: spark-sql, global-temp-view, views
Status: collected

Creates a cluster-wide global temporary view and a session-scoped temporary view.
*/

CREATE OR REPLACE GLOBAL TEMP VIEW us_origin_airport_SFO_global_tmp_view AS
SELECT date, delay, origin, destination FROM us_delay_flights_tbl WHERE origin = 'SFO';

CREATE OR REPLACE TEMP VIEW us_origin_airport_JFK_tmp_view AS
SELECT date, delay, origin, destination FROM us_delay_flights_tbl WHERE origin = 'JFK';
