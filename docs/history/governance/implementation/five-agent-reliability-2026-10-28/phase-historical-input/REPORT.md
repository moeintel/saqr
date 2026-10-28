# Historical inputs preserved

Two exact retained-input mappings bind dated snapshot checks to the preserved Research intake v2 source and its original contract test. Neither an expected historical hash nor any locked original changed. The current v3 unit/integration tests still import active code directly.

The initial full web run had 892 passes and 9 failures, all blocked by the first changed input. The intermediate run had 899 passes and 2 failures at the second input. After binding both exact predecessors, all 901 web tests passed, as did syntax/build. Failed and successful log hashes are retained in CHECKS.json. No production source, native state, browser interaction or provider action was changed by this test-only repair.
