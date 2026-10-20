// Test-only snapshot comparison. Successors are exact reviewed versions, not skips.
export function inspectPreservation(baseline, successors, currentHash) {
  for (const [path, change] of Object.entries(successors)) {
    if (!Object.hasOwn(baseline, path) || change.before !== baseline[path]
        || !/^[a-f0-9]{64}$/.test(change.after) || !change.reason?.trim()) {
      throw new Error(`Invalid approved snapshot successor: ${path}`);
    }
  }
  const mismatches = [], generatedExcluded = [], approvedApplied = [];
  for (const [path, original] of Object.entries(baseline)) {
    if (path.split('/').includes('__pycache__') && path.endsWith('.pyc')) {
      generatedExcluded.push(path);
      continue;
    }
    const expected = successors[path]?.after ?? original;
    const actual = currentHash(path);
    if (actual !== expected) mismatches.push({path, expected, actual});
    else if (Object.hasOwn(successors, path)) approvedApplied.push(path);
  }
  return {mismatches, generatedExcluded, approvedApplied};
}
