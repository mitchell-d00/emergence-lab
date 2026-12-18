// Run in the loaded Emergence Lab. This replaces the visible experiment.
(() => {
  const lab = window.EmergenceLab;
  const initial = lab.create({
    module: 'life', seed: 'api-glider-v1',
    rules: {birth: [3], survival: [2, 3]},
    cells: [[21, 19], [22, 20], [20, 21], [21, 21], [22, 21]]
  });
  const comparison = lab.compare({
    base: initial, parameter: 'survival2', value: 0, steps: 4
  });
  lab.load(initial);
  const result = lab.advance(4);
  return {initial, result, comparison};
})();
