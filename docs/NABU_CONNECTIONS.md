# Nabu connections · v1

Run a small cellular experiment through a discoverable connection, then optionally retain its reported result in the original MPLPB reader. Emergence Lab and MPLPB remain independently usable.

## From an iPad or browser

1. Open Nabu’s **Connections** page and choose **Open connected workspace**, then **Connect Emergence Lab**. Keeping the workspace on the tools’ origin avoids blocked third-party persistence.
2. In the tool panel, inspect the requesting address and choose **Allow this session**. Declining executes no engine operation.
3. Choose a seed and 1–120 generations, then **Run comparison**. This compares the same five-cell glider under Conway rules with survival-at-two disabled in B. Both copies start from the same frozen checkpoint. The main lab and sound remain untouched by this pure comparison; a newly created lab frame is paused.
4. Download the run receipt if wanted. Its digest checks retained bytes; it is not independent certification that an experiment occurred or that its interpretation is correct.
5. **Save in MPLPB** asks separately in the tool panel. Approving creates a new collection and imports explicitly supplied text containing the reported measurements and receipt. It does not inspect another collection or send its contents to Nabu's server.
6. Ask a Strict question about this saved source. The workspace uses the actual record ID returned by import; it does not invent a DOC identifier. A completed API call is distinct from a supported answer. Inspect the native support, citation and source-hash fields. A refusal remains a refusal.
7. Export the source collection for portability. Disconnect closes the adapter frames and drops its in-memory run map. Explicitly saved collections remain in the original engine's local browser storage.

This release connects the existing `EmergenceLab.create/compare` API and `MPLPB.createCollection/importSource/query/exportCollection` APIs. No reader grammar, provenance rule, simulation kernel or sound permission is changed. OneOwner's separate runtime is listed for discovery; an automatic OneOwner connection is not asserted by this adapter.

## Discovery and registration

`.well-known/nabu-project.json` declares the adapter version, permitted operations, transport, bounds and source-asset hashes. `python build.py` regenerates it and the portable lab; `python build.py --check` rejects stale outputs. Nabu publishes an approved manifest digest in its capability registry. A different manifest remains a version mismatch until the owner reviews and republishes the registration.

Nabu's shared registry is owner-published. Browser-side candidate announcements and exported registration files are proposals belonging to that local instance; they do not publish into the shared catalog. No anonymous remote registration/write service is asserted. People can carry manifests and receipts into another Nabu instance without a model provider or account.

## Transport and authority

The tool-hosted Nabu client opens this project's `connections.html` in a visible iframe. The adapter accepts a fresh `MessageChannel` only from its actual parent with a nonopaque HTTPS origin (or explicit loopback for local testing), displays that origin, and waits for a local click. A channel-bound session and request IDs scope subsequent calls. Unknown operations, fields, invalid limits, duplicate IDs and requests beyond the session budget are rejected before dispatch. One request runs at a time.

This is a scoped application interface, not a security sandbox for arbitrary scripts at the same origin. GitHub Pages projects share an origin; the adapter exposes a fixed method list and only its own newly created collection. It does not grant a caller a general page evaluator or access to other browser storage. Storage can be partitioned by top-level site. The retained first cross-site native attempt was correctly refused for blocked storage; the tool-hosted workspace keeps these frames first-party. Initial engine loading needs network access; the separate portable lab remains available for offline experiments. The connection page needs its same-origin MPLPB application path, so fully disconnected cross-app hosting is not claimed.

The adapter verifies its manifest's deployed asset bytes before accepting the session, and runs the checked standalone lab bytes in its own frame. The native MPLPB application is loaded from its existing same-origin public path. Receipts identify the lab/adapter manifests and reported API version; a native support result concerns the supplied source, not independent reproduction or a universal performance claim.

## Outcomes and limits

Connection, operation, integrity and native-support statuses are separate. `not-run` covers a declined action or a request rejected before dispatch. `failed` records a dispatched operation error. A collection created before a failed import is retained and reported as a partial effect; retrying the same run does not create duplicate collections. No rollback across native calls is promised.

No held comparative material is used. These are authored engineering checks. Existing frozen research grades remain unchanged. Physical iPad/Safari use and independent user testing need their own observations.
