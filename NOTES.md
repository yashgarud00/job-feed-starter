The feed was missing freshers because experience ranges used their maximum and aliases were case-sensitive.
Dedupe was case-sensitive and city normalization did not ignore capitalization.
Fixed lowest-year parsing, city alias normalization, and case-insensitive dedupe.
Added search() with safe optional fields, normalized cities, role matching, and newest-first sorting.
Added FastAPI GET /jobs and root/OpenAPI endpoints, including a fresher-only toggle.
Added focused search/API tests; original tests remain unchanged.
Kept the 325-job JSON unchanged and did not add frontend deployment.
