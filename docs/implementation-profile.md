# z-drive-gog Implementation Profile

Date: 2026-09-05 | Prepared by: Manus | Status: Release Candidate, pilot pending

## Identity and Ownership

| Field | Value |
|---|---|
| Skill display name | z-drive-gog |
| Canonical identifier | z-drive-gog |
| Owner or publisher | ZedBiz / Jack |
| Repository | https://github.com/ZedBiz44/z-drive-gog-Skill |
| Authoritative branch | main |
| License or attribution decision | Original ZedBiz skill guidance. GOG command names and behavior are referenced from OpenClaw gogcli documentation. |
| Naming exception | None. |

## Purpose and Scope

| Field | Value |
|---|---|
| Primary job | Use GOG to find, read, export, save, organize, share, trash, and recover approved Google Drive client files and folders. |
| Intended users | ZedBiz AI agents working with approved Google accounts and client folders. |
| Positive triggers | Requests to locate, read, export, upload, create, copy, rename, move, archive, share, or remove Drive artifacts and folders. |
| Requests that must not trigger | GitHub source work, code, Skills, infrastructure, technical issues, Notion planning, SOPs, decisions, secrets, or general unrelated research. |
| Included actions | Read, export, upload, create folder, copy template, rename, move, archive, guarded overwrite, guarded sharing, recoverable trash, and verified receipt logging. |
| Excluded actions | Credential administration, broad Drive-wide discovery, background sync/watchers, undocumented raw Drive operations, public sharing without approval, ownership transfer without approval, bulk permissions without approval, and permanent deletion without approval. |

## Platforms and Packaging

| Field | Value |
|---|---|
| Supported platform | OpenClaw using the installed GOG client. |
| Authoring source path | GitHub repository `ZedBiz44/z-drive-gog-Skill`. |
| Deployable package path | `dist/z-drive-gog/` generated from the repository. |
| Required platform adapters | None. This is an OpenClaw-only skill. |
| Target installation locations | Confirm the pilot agent’s active OpenClaw skill root before installation. |
| Platform validators | `validate_skill.py`, package validation, `openclaw skills list`, fresh-session trigger tests, and live Drive verification. |

## Controls and Approval

| Field | Value |
|---|---|
| Default operating mode | Complete Drive operation skill. Routine reversible work is authorized only where the current assignment clearly calls for it. |
| Human approver | Jack. |
| Pilot agent or environment | To be selected by Jack before deployment. Use a non-production test-client folder and an approved account. |
| Wider rollout rule | Stop after one agent completes the full evidence sequence. Jack approves any rollout beyond that agent. |
| Stop and escalation conditions | Wrong account, missing client mapping, failed boundary proof, unresolved shortcut target, unknown write outcome, unapproved risky action, leaked data, schema mismatch, or content safety issue. |
| Retry limit | Three retries for temporary read failures only. Never blindly retry an uncertain write. |

## Security and Rollback

| Field | Value |
|---|---|
| Security review record | [security-rollback-review.md](security-rollback-review.md) |
| Approved data and source boundaries | Selected account, configured client folder tree, approved task workspace, configured templates, and private runtime registry. |
| Approved execution boundaries | Installed GOG command schema, constrained argument arrays, private cache and receipt log, and explicit approval gates. |
| Last known-good commit or release | Pending initial validated commit. |
| Rollback owner | Jack authorizes; responsible technical agent executes. |
| Verified rollback or removal procedure | Defined in the security review; confirm during the first pilot. |

## Completion Evidence

| Field | Evidence |
|---|---|
| Structural validator result | Repository and deployable package validation passed on 2026-09-05. |
| Platform validator result | Pending target-agent installation and live GOG check. |
| Trigger-test record | [pilot-test-record.md](pilot-test-record.md) |
| Pilot result | Pending. |
| Deployed commit or release | Initial published source commit `ff3dfcb`; final documentation commit pending. |
| GitHub issue or change record | https://github.com/ZedBiz44/z-drive-gog-Skill/issues/1 |
| Notion operational summary | https://app.notion.com/p/3d2a3e33d5818171a530f5aa9c573b86 |
| Final approver and date | Pending Jack approval for pilot deployment and later wider rollout. |

## Agent account binding

The optional setup helper expects a private file at WORKSPACE/.drive-account-pin outside the skill package. It holds the agent label, a space and the SHA-256 hex digest of the approved GOG email encoded in UTF-8 without a newline. Owner must match the service user. Use mode 0600. A changed account requires explicit review. The pin checks account selection and does not grant Drive access.

Run python3 scripts/drive_setup.py --check as the service user to test the binding and live Drive metadata. The assignment supplies the approved folder ID and client code. Runtime mappings live in /dev/shm under a private per-user directory. They expire on restart and rebuild from the approved assignment. Agents need separate service users or isolated shared memory. Existing private registries still take precedence. Run python3 tests/test_drive_setup.py for offline scope tests.
