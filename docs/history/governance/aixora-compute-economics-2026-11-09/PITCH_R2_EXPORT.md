# AIXORA revised cover approval and export

On 9 November 2026, Mohammad Abu Jafar approved the revised cover in `2c44143c` and requested that the Capstone pages in Saqr be updated.

[Approved revised PDF](../../../../web/src/ai-project/assets/aixora/demand-capacity/AIXORA_Capstone_Proposal_AI_Compute_Economics_r2.pdf)

SHA-256: `52cba128f63068df4e166c8a086170dd49ff89e7b2129919878885849af2ee3d`

The export replaces page one and retains the six approved research pages, PDF tags and bookmarks. The cover matches the approved rendering and the six body pages match the prior PDF pixel for pixel. The Proposal download points to this edition. The approved PowerPoint carries the same pitch in the opening speaker notes.

## Local Capstone update

The 9 November update exchanged the static web directory atomically on the private loopback Saqr instance at port 4363. It changed ten Capstone paths and preserved a full rollback copy. The backend process continued running with the same PID. The update touched no application data or operating configuration.

Live browser verification checked the exact approved proposal copy, both slogans, the original opening question, all seven sheets and seven slides, and the opening speaker notes. The PDF and PowerPoint downloads matched the approved artifacts byte for byte. All 1,184 web tests, syntax checks and the build passed.
