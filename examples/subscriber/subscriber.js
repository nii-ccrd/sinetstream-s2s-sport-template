import { openDashboard, initialModel, mountPanels, sampleOf } from '/ui/packages/subscriber-web/index.js';

const status = document.querySelector('[role=status]');
const host = document.getElementById('viewer');
const params = new URLSearchParams(location.search);
const lifetime = new AbortController();
const signal = lifetime.signal;
window.addEventListener('pagehide', () => lifetime.abort(), { once: true });

// An example Sport rule. Keep units explicit and leave missing values absent.
function mark(row) {
  const fix = row.records?.find(r => r.n === 'gps/fix');
  if (fix?.v === 0) return '未測位を記録';
}

async function openExample() {
  const response = await fetch('./fixed.json', { signal });
  if (!response.ok) throw Error('prepare.py で固定入力を用意してください。');
  const { tool, players, start, finish, rows } = await response.json();
  signal.throwIfAborted();
  const session = { players, start, finish, latest: rows.at(-1).observed_at,
    timezone: 'Asia/Tokyo', running: false, cameras: [], state: [] };
  const model = initialModel(session, tool, {});
  signal.addEventListener('abort', () => model.close(), { once: true });
  for (const row of rows) {
    const sample = sampleOf(row, session, tool);
    if (!sample) continue;
    sample.event = mark(row);
    model.push(sample);
  }
  model.streams = '固定入力';
  mountPanels(host, model, ['players', 'track', 'waveform', 'events']);
  status.textContent = '固定入力を表示しています。実際の記録には接続していません。';
}

async function start() {
  if (!location.search) return openExample();
  const id = params.get('session'), team = params.get('team'), view = params.get('view');
  const uuid = /^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/i;
  if (!uuid.test(id) || !uuid.test(team) || !['athlete', 'coach'].includes(view)) {
    throw Error('Session・TeamのUUIDとviewを確認してください。');
  }
  status.textContent = '表示できる記録を確認しています…';
  const result = await openDashboard(host, { id, team, view }, {
    signal, tool: 'tracker-dashboard', event: mark,
    invalid() { status.textContent = '閲覧範囲が変わりました。'; },
  });
  status.textContent = result.model.session.name;
}

start().catch(error => {
  if (signal.aborted) return;
  const retry = document.createElement('button');
  retry.textContent = '再試行';
  retry.onclick = () => location.reload();
  status.replaceChildren(error.message, retry);
});
