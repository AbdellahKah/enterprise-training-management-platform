# Validation status — v0.1

Verified in the build environment:

- 20 standalone Python unit tests passed, including CSV/XLSX parsing, duplicate IDs, required fields, capacity, explicit eligibility, normalized completion history, inclusive overlap, 14/15-day spacing boundary, deterministic department rotation, reference checks, reconciliation and sequential rerun protection.
- Synthetic scenario: 48 employees, 12 sessions, 135 explicit eligibility pairs, 7 historical completion records, 120 available seats, 110 proposed enrollments, 48 distinct participants. The remaining 10 seats are unfilled under this deterministic heuristic and constraints. This does not establish optimality.
- Python source compilation succeeded.

Not verified in the build environment: Django migrations and API integration, React TypeScript production build, browser interactions, PostgreSQL integration, remote CI. Framework packages were unavailable in this environment. Five Django API tests and the CI configuration are included for local/remote execution. No production authentication or deployment is claimed.

## v0.2 validation

The user reported successful v0.1 installation on Linux (20 standalone tests, 5 Django API tests, migrations, frontend production build). Browser screenshots showed 110 saved enrollments and zero additional proposals after rerun.

For v0.2, all 20 existing standalone tests pass in the build environment. Python compilation and TSX syntax checks pass. Five new API tests cover employee directory, import persistence, duplicate rejection, atomic invalid-row rejection and explicit eligibility. Django and frontend dependencies are unavailable in the build environment; v0.2 API tests, full frontend build, PostgreSQL and browser verification are pending local execution.

## v1.0 final portfolio release

- 29 standalone Python tests passed in the build environment (20 original + 9 optimizer/report tests).
- HiGHS certified 110/120 seats as the maximum-cardinality optimum for the original synthetic scenario. Constraint verification and rerun tests passed. A separate case demonstrates a two-seat solution versus one for greedy.
- Excel workbook opened successfully, formula-like text escaped; PDF generated successfully. Python compilation and TSX transpilation/syntax checks passed.
- Static dashboard generated from the optimized synthetic scenario.
- 14 Django API tests and three CI jobs are included, but final-release Django integration, full React production build, browser interactions and PostgreSQL have not run here because framework dependencies were unavailable. The user verified those v0.1 local checks except PostgreSQL; v0.1 browser allocation and rerun were successful.

## Final local and remote acceptance — December 7, 2026

- v1.0 local Linux installation: 29 standalone tests and 14 Django tests passed; migrations and schema checks passed; React/TypeScript production build succeeded.
- Initial GitHub Actions workflow: backend, frontend and PostgreSQL jobs all passed. [Run evidence](https://github.com/AbdellahKah/enterprise-training-management-platform/actions/runs/47824893287).
- Full browser acceptance for v1.0 and concurrent stress testing remain unverified. This is an unauthenticated loopback-only demonstration, not a production deployment.
