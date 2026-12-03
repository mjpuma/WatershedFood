# Repository separation — pilot checkpoint (2 December 2026)

Original repository: `mjpuma/CMIP_RiverBasin`, base commit `931c93cefa4dedf7e82b6a0e29b32fd5e1f30659`, protected by the non-destructive backup branch `archive/pre-watershed-split-2026-12-02`. New working name: `WatershedFoodSystems`. The destination is private by default to avoid inadvertently publishing an unpublished report. Both repositories retain the shared watershed geometry script and associated workflows; no AgriMate, SHEAF or shared raw-data directory changes are made.

The full report archive has 145 manifest-verified files plus the manifest itself. The embedded PDF is the canonical checksum-verified version; the separately delivered 46-page PDF has identical extracted text but a different byte checksum. Research conclusions, data, plots and scripts are preserved without modifying the frozen archive. All bulk source datasets remain external to GitHub; only compact inputs and outputs are archived. The complete pre-prune checkpoint is pushed in the new repository before either repository is cleaned up.

## Historical artifacts

Seven exact ZIPs were retrieved from the original GitHub Actions runs and are described in `pilot_artifacts/manifest.json`. Artifact-dependent workflows stage those inputs via `scripts/stage_pilot_artifact.py`, with SHA-256 verification. Workflows with live inputs remain manually runnable. This does not create a fresh live workflow dependency graph: future refreshed data must be explicitly versioned and passed to the downstream jobs. The historical Amazon and Mekong audit workflows retain their original input versions; a diagnostic run may reproduce a previously observed anomaly. Historical links in documentation remain provenance links, not active dependencies.

## Validation gates

The standalone pilot CI verifies the immutable archive and artifact checksums, compiles source scripts, regenerates all figures and the report offline and checks the numerical summary against archived values. It does not validate the live external downloads or all scientific claims. The climate-only candidate branch is checked by its existing synthetic Python test workflow before any change is merged to climate master. Neither repository is force-pushed, and both local checkouts are verified against their corresponding remote branches. If a gate fails, preserve the archive and candidate branch and resolve the failure before proceeding.
