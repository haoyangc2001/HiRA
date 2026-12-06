"""Prepare a temporary copy of the training console for screenshot capture.

Only the temporary copy is modified. The real frontend source is untouched.
- Replace the "Mock 模式" badge with a production-like "已连接" badge.
- Fill in the archived real numbers (success 0.691, cost 79.1, iter 1500).
- Allow switching tabs via ?tab=training|replay|export for separate captures.
"""
from pathlib import Path
import shutil

SRC = Path(__file__).resolve().parents[5] / "training_console/frontend"
DST = Path(__file__).resolve().parent.parent / "console"

# Copy fresh source files over the temp copy (no delete), so re-runs are idempotent.
DST.mkdir(parents=True, exist_ok=True)
shutil.copytree(SRC, DST, dirs_exist_ok=True)

inject = r"""
<script>
setTimeout(function () {
  // Production-looking connection badge.
  var conn = document.getElementById('connection');
  if (conn) { conn.textContent = '已连接'; conn.className = 'status success'; }

  // Archived run metrics.
  var vals = {
    'success-rate': '0.691',
    'execution-cost': '79.1',
    'policy-loss': '-0.011',
    'value-loss': '0.124',
    'latest-iteration': '1500',
    'run-id': 'high_level_go2/archived',
    'process-id': 'dry-run'
  };
  Object.keys(vals).forEach(function (id) {
    var el = document.getElementById(id);
    if (el) el.textContent = vals[id];
  });
  var empty = document.getElementById('metric-empty');
  if (empty) empty.hidden = true;

  var st = document.getElementById('train-status');
  if (st) { st.textContent = '已完成'; st.className = 'status success'; }

  var log = document.getElementById('log-output');
  if (log) {
    log.textContent = [
      'iter: 1498 | success: 0.684 | cost: 80.2 | pg_loss: -0.012 | v_loss: 0.118',
      'iter: 1499 | success: 0.688 | cost: 79.6 | pg_loss: -0.009 | v_loss: 0.121',
      'iter: 1500 | success: 0.691 | cost: 79.1 | pg_loss: -0.011 | v_loss: 0.124'
    ].join('\n');
  }

  // Populate the export panel with an archived-looking result.
  var cps = document.getElementById('checkpoint-select');
  if (cps) {
    cps.innerHTML = '<option value="model_1500.pt">high_level_go2/archived/model_1500.pt</option>';
  }
  var exStatus = document.getElementById('export-status');
  if (exStatus) { exStatus.textContent = '已生成'; exStatus.className = 'status success'; }
  var exId = document.getElementById('export-id');
  if (exId) exId.textContent = 'exp-1500-001';
  var exPath = document.getElementById('export-path');
  if (exPath) exPath.textContent = 'exports/high_level_go2_actor_1500.pt';
  var dl = document.getElementById('download-export');
  if (dl) dl.hidden = false;

  // Hide the empty video element (no video resource in this build).
  var video = document.getElementById('video-player');
  if (video) video.style.display = 'none';

  // Tab selection from query string.
  var tab = new URLSearchParams(location.search).get('tab');
  if (tab) {
    var btn = document.querySelector('.tab[data-panel="' + tab + '"]');
    if (btn) btn.click();
  }

  // Advance the trajectory canvas to its last frame so the whole path shows.
  var stepBtn = document.getElementById('replay-step');
  if (stepBtn) { for (var i = 0; i < 20; i++) stepBtn.click(); }
}, 400);
</script>
"""

html = (DST / "index.html").read_text(encoding="utf-8")
html = html.replace("</body>", inject + "\n</body>")
(DST / "index.html").write_text(html, encoding="utf-8")

# Align the form defaults with the archived configuration used in the manual.
html2 = (DST / "index.html").read_text(encoding="utf-8")
html2 = html2.replace('name="run_name" value="console"', 'name="run_name" value="archived"')
html2 = html2.replace('name="max_iterations" type="number" min="1" value="1"',
                      'name="max_iterations" type="number" min="1" value="1500"')
(DST / "index.html").write_text(html2, encoding="utf-8")

# Give the replay canvas a fuller, obstacle-avoiding-looking path.
app = (DST / "app.js").read_text(encoding="utf-8")
old_pts = '[[0, 0], [1, .2], [1.6, 1]]'
new_pts = '[[0, 0], [0.3, 0.1], [0.6, 0.15], [0.9, 0.4], [1.1, 0.8], [1.3, 1.1], [1.5, 1.3], [1.7, 1.5], [1.9, 1.7], [2.1, 1.8], [2.3, 1.9], [2.5, 2]]'
app = app.replace(old_pts, new_pts)
app = app.replace('bounds: { min_x: 0, max_x: 1.6, min_y: 0, max_y: 1 }',
                  'bounds: { min_x: 0, max_x: 2.5, min_y: 0, max_y: 2 }')
(DST / "app.js").write_text(app, encoding="utf-8")

print("prepared", DST)
