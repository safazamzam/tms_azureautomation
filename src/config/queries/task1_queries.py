# Task 1: Morning Data Collection SQL Queries
# ===========================================
# New Relic NRQL queries for monitoring job completion

# Query for checking prepaid job completion logs
PREPAID_JOB_COMPLETION_QUERY = """
SELECT level, message FROM Log 
WHERE allColumnSearch('jdaPrePaidRpaJob job completed', insensitive: true)  SINCE today
"""

# Query for checking regular job completion logs
REGULAR_JOB_COMPLETION_QUERY = """
SELECT level, message FROM Log 
WHERE message LIKE '%jdaRegularRpaJob job completed%' SINCE today
"""

# Note: Task 1 primarily uses New Relic NRQL queries and Azure Blob Storage operations
# The above queries are executed against New Relic's GraphQL API, not SQL databases