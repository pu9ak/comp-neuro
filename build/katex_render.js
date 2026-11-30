// stdin: JSON [[tex, display], ...]  -> stdout: JSON [html, ...]
const katex = require('katex');
let d = ''; process.stdin.on('data', c => d += c).on('end', () => {
  const items = JSON.parse(d);
  const out = items.map(([tex, disp]) => katex.renderToString(tex, {displayMode: disp, throwOnError: true, output: 'htmlAndMathml'}));
  process.stdout.write(JSON.stringify(out));
});
