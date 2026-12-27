#!/usr/bin/env python3
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

root=Path(__file__).resolve().parents[1]
html=(root/"index.html").read_text(encoding="utf-8")
ids=re.findall(r'<[^>]+\bid=["\']([^"\']+)["\']',html,re.I)
dupes=sorted({x for x in ids if ids.count(x)>1})
if dupes:
    raise SystemExit("duplicate HTML ids: "+", ".join(dupes))
blocks=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",html,re.S|re.I)
inline="\n".join(blocks)
with tempfile.NamedTemporaryFile("w",suffix=".js",encoding="utf-8",delete=False) as f:
    f.write(inline); name=f.name
p=subprocess.run(["node","--check",name],text=True,capture_output=True)
if p.returncode:
    raise SystemExit(p.stderr or p.stdout)
for required in ("now-view","nowGrid","review-ledger.json","renderNowView","slow-monitor","topviewCapacity"):
    if required not in html:
        raise SystemExit("missing site contract: "+required)

# Prevent regressions that turn maintenance/telemetry degradation into a false
# owner-facing master-sync failure.
contracts = (
    "const authoritativeHealthy=s.health==='ok'&&instruction!=='error'&&masterHashMatches;",
    "const topviewWarning=authoritativeHealthy&&(!topviewFresh||!topviewContractHealthy);",
    "Проверка Topview устарела",
    "$('metricSlow').textContent=runtimeTopview.occupied+' из '+runtimeTopview.capacity;",
    "$('metricSlowMeta').textContent='Свободно '+runtimeTopview.free;",
    "cap.innerHTML='занято '+occupied+' из '+capacity+' · свободно '+free",
    "$('projectStatus').textContent=`${s.scenes} активных сцен · ${s.prompt_texts} промтов · ${s.work_items_count} рабочих направлений`;",
)
for required in contracts:
    if required not in html:
        raise SystemExit("missing fail-safe health contract: "+required)

# Owner-facing UI invariants: slot-aware Topview summary, comfortable sidebar,
# compact current-work panel, montage chooser, and scroll-to-top control.
for required in (
    'id="metricSlowMeta"',
    "Свободно '+runtimeTopview.free",
    'id="backToTop"',
    'id="sideResize"',
    '--sidebar-width:328px',
    'SIDEBAR_DEFAULT=328',
    '<div id="filters" class="filters"></div>',
    'now-card-head',
    '.now-card.now-next .now-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))',
    "'now-next'",
    'Инструкции: СВЕРКА >3 Ч НАЗАД',
    'id="analysisPicker"',
    '>Монтажный разбор</summary>',
    'Seregius_montazhny_razbor.html',
    'Seregius_montazhny_razbor-2.html',
    '>Первая версия<',
    '>Вторая версия<',
):
    if required not in html:
        raise SystemExit("missing compact owner UI contract: "+required)
if '>Монтажный разбор фильма<' in html:
    raise SystemExit("montage analysis chooser label must not contain the word фильма")
if 'id="filterPanel"' in html:
    raise SystemExit("left sidebar filters must remain directly visible, not collapsed")
if 'grid-template-columns:292px minmax(0,1fr)' in html:
    raise SystemExit("regressed to over-compacted sidebar width")
if 'GitHub main — канон · Drive — копия' not in html:
    raise SystemExit("sidebar authority subtitle must remain concise and one-line friendly")
if 'ПРОВЕРКА УСТАРЕЛА' in html:
    raise SystemExit("instruction freshness wording must clarify that the verification timestamp, not the instructions, is stale")
if 'id="metricWorkIds"' in html:
    raise SystemExit("work card must not dump raw W5…W15 identifiers")
if 'id="schema"' in html:
    raise SystemExit("internal schema_version must not be shown in owner-facing technical info")

# Monitor freshness: stale scheduler observation must not look like a new
# autonomous run; the owner should see the last verified healthy cycle.
for required in (
    "const monSuccessAge=monEv.successAge",
    "SF.monitorEvidence(",
    "unreportedSchedulerRun=!monEv.copyStale&&Number.isFinite(schedulerObservedMs)",
    "chip('Успешный цикл',monSuccessAge",
    "chip('Запуск без отчёта',ageInfo(schedulerObservedAt)",
):
    if required not in html:
        raise SystemExit("monitor freshness regression: "+required)
if "chip('Запуск задачи',ageInfo(monitor.scheduler_observation.last_run_time)" in html:
    raise SystemExit("old scheduler timestamp must not masquerade as current monitoring activity")

# Canonical authority is GitHub main: obsolete Drive-origin owner labels are forbidden.
for old_label in ('Drive — канон','Drive→GitHub','Drive ↔ GitHub','Канон остаётся в Google Drive','7 канонических Drive-инструкций'):
    if old_label in html:
        raise SystemExit('obsolete Drive-authority label returned: '+old_label)
for label in ('GitHub main — канон · Drive — копия',"chip('Проверка GitHub',",'Семь канонических инструкций GitHub main проверены'):
    if label not in html:
        raise SystemExit('GitHub canonical label is missing: '+label)

# Topview owner buttons must be placed inside the Scene column, not the narrow Status
# column, and should remain a horizontal group with the same styling as scene buttons.
for required in (
    "box.className='owner-btns tv-scene-actions'",
    "tr.cells[1]?.appendChild(box)",
    ".topview-table .tv-scene .tv-scene-actions{display:flex;flex-wrap:nowrap;",
    ".topview-table .tv-scene .tv-scene-actions .owner-btn{flex:0 0 auto;white-space:nowrap}",
    "(tr.dataset.finished?DONE_ACTIONS.filter(([a])=>!(a==='tv_drop_task'&&tr.querySelector('.tv-status.success'))):TV_ACTIONS)",
):
    if required not in html:
        raise SystemExit("Topview owner button layout regression: "+required)
if "tr.cells[3]?.appendChild(box)" in html:
    raise SystemExit("Topview owner buttons cannot be placed in Status column")

# Both montage-analysis versions must remain published. The second file is large
# and must never regress to an empty placeholder while the chooser still links to it.
analysis_v1=root/"Seregius_montazhny_razbor.html"
analysis_v2=root/"Seregius_montazhny_razbor-2.html"
if not analysis_v1.exists() or analysis_v1.stat().st_size < 10000:
    raise SystemExit("first montage analysis is missing or unexpectedly small")
if not analysis_v2.exists() or analysis_v2.stat().st_size < 1000000:
    raise SystemExit("second montage analysis is missing, empty or unexpectedly small")
analysis_v2_text=analysis_v2.read_text(encoding="utf-8")
for required in ("монтажно-сюжетный разбор новой сборки","01:03:42,848"):
    if required not in analysis_v2_text:
        raise SystemExit("second montage analysis content contract failed: "+required)

# 09.10 audit P0: honest freshness, pinned local Markdown renderer, no browser GitHub API.
for required in (
    '<script src="vendor/marked-15.0.12.min.js"></script>',
    "content.innerHTML=safeHtml(marked.parse(md),",
    "armThumbFallback(content)",
    "references/thumbs/manifest.json",
    'id="sideToggle"',
    'class="side side-open"',
    'aria-expanded="true"',
    '✕ Скрыть фильтры и оглавление',
    'id="freshnessLine"',
    "const STALE_MIN=120",
    "healthClass='warn'",
    "fetch(bust('ci-status.json')",
    "fetch(bust('automation-monitor-status.json')",
    "status-freshness.js?v=20261126",
    "SF.slowLineAlarm(age.state)",
):
    if required not in html:
        raise SystemExit("missing freshness/renderer contract: "+required)
for forbidden in ("api.github.com", "cdn.jsdelivr.net/npm/marked/marked.min.js"):
    if forbidden in html:
        raise SystemExit("forbidden dependency returned: "+forbidden)
if not (root/"vendor"/"marked-15.0.12.min.js").is_file():
    raise SystemExit("vendored marked 15.0.12 is missing")
if not (root/"ci-status.json").is_file():
    raise SystemExit("ci-status.json is missing")

print("site contract ok; duplicate ids=0; inline JS syntax ok; montage versions ok; fail-safe health contract ok")

if "link.textContent='▶ Ролик '+(i+1)" not in html or "videosRow(tools).appendChild(link)" not in html:
    raise SystemExit("Per-scene finished video link regression")
# 13.10.2026 owner site requests: video links on their own line, no technical rule text, no duplicate slow label
for required in (
    ".scene-videos{flex:0 0 100%",
    "videosRow(tools).appendChild(link)",
    "/^Правило владельца \\(11\\.10\\.2026\\)/",
    "технически завершён|снят[аоы]? с учёта|завершил\\S* ошибкой|Редакционная приёмка отдельно",
    "while(el.nextSibling)el.nextSibling.remove()",
    "mk.push(...n.querySelectorAll('strong.slow-status'))",
    "m0.textContent='✅ ГОТОВО — ждёт решения владельца'",
    "el.textContent.includes('В МЕДЛЕННОЙ ГЕНЕРАЦИИ')){const br=el.previousElementSibling",
    "['owner_task','✎ Задача','',null]",
    "const TIP={",
    "function sceneDoneState(sid)",
    "m.className='mini done';m.textContent='✅ готово'",
    "chips.push(ds==='done'?['✅ Готово','done']",
    ".scene-videos{flex:0 0 100%;order:3;",
    "<br><span class=\"tv-eta-date\">",
):
    if required not in html:
        raise SystemExit("Owner site request regression (13.10): " + required)
if "Ежечасная проверка подхватит" in html:
    raise SystemExit("Stale hourly-check text is back in the owner panel")
# Slow-result retention regression guard (13.10.2026):
# terminal rows are owner-controlled, not aged away or filtered by reviewed.
for required in (
    "function sceneResultAttempts(sceneId,tv){",
    "return runtimeSlowIds().filter(sid=>!active.has(sid)).map(sid=>{",
    "topviewResultLinks(sid,tv)",
    "topview-task-map.json?fresh=",
    "TOPVIEW_FILM_BOARD='1a6244cf1ae747ef847d949a80d6133c'",
    "else if(summary.finishedStatus==='success'){badge.classList.add('done')}",
    "const DONE_ACTIONS=[['tv_drop_task','Не ждать'",
):
    if required not in html:
        raise SystemExit("Topview completed slow retention/link regression: " + required)
for forbidden in ("now-done>21*864e5", "l&&l.reviewed===true"):
    if forbidden in html:
        raise SystemExit("Topview completed rows must never expire without owner decision: " + forbidden)

# Verified Topview MP4 Drive backup links are separate from Topview deep links.
for required in ("topview-video-archive.json?fresh=", "function archivedDriveUrl(taskId,sceneId){", "function syncArchivedSceneLinks(){", "💾 Drive ", "💾 MP4 ", "syncArchivedSceneLinks();"):
    if required not in html:
        raise SystemExit("Archived Drive MP4 link regression: " + required)
# Drive's own viewer cannot play these MP4s (written over text seed files, no video preview) and Drive refuses
# cross-site video requests, so links open videos.html, which plays through the Supabase drive-video stream (20.10.2026).
if "yandex_public_key" not in html:
    raise SystemExit("Scene cards must open a Yandex-only archive row, not only a Drive file_id")
if "return 'videos.html?task='" not in html or "return 'https://drive.google.com/file/d/'" in html:
    raise SystemExit("Archived MP4 links must open videos.html, not the Drive viewer")
if 'href="videos.html"' not in html:
    raise SystemExit("Main page must keep the «Ролики по сценам» button")
if "location.replace('videos.html'" not in (root / "video.html").read_text(encoding="utf-8"):
    raise SystemExit("video.html must redirect old links to videos.html")
video_page = (root / "videos.html").read_text(encoding="utf-8")
for required in ("topview-video-archive.json", "functions/v1/drive-video?id=", "<video controls playsinline", "/^[0-9a-f]{32}$/", "projects.js"):
    if required not in video_page:
        raise SystemExit("videos.html regression: " + required)
# Yandex Disk playback for every project (owner decision 26.11.2026): Yandex answers 403 to a video request
# with a foreign Referer, so pages that play or link videos must send none; the shared logic is video-source.js.
REFERRER_META = '<meta name="referrer" content="no-referrer">'
for page in ("videos.html", "film.html", "references.html"):
    if REFERRER_META not in (root / page).read_text(encoding="utf-8"):
        raise SystemExit(page + " must keep " + REFERRER_META + " (Yandex Disk refuses foreign Referer)")
if "video-source.js" not in video_page or "AIFP_VIDEO" not in video_page:
    raise SystemExit("videos.html must play through video-source.js")
video_source = (root / "video-source.js").read_text(encoding="utf-8")
for required in ("https://cloud-api.yandex.net/v1/disk/public/resources/download?public_key=",
                 "functions/v1/drive-video?id=", "yandex_public_key", "window.AIFP_VIDEO="):
    if required not in video_source:
        raise SystemExit("video-source.js regression: " + required)
_vs = subprocess.run(["node", "--check", str(root / "video-source.js")], text=True, capture_output=True)
if _vs.returncode:
    raise SystemExit("video-source.js: " + (_vs.stderr or _vs.stdout))
# Same archive format in every project: <project root>/topview-video-archive.json.
_YA_KEY = re.compile(r"^https://(yadi\.sk|disk\.yandex\.(ru|com))/(i|d)/[A-Za-z0-9_-]{6,}$")
_archives = [("seregius", root / "topview-video-archive.json")] + [
    (d.name, d / "topview-video-archive.json") for d in sorted((root / "projects").iterdir()) if d.is_dir()]
for _pid, _path in _archives:
    if not _path.exists():
        continue
    _arch = json.loads(_path.read_text(encoding="utf-8"))
    _videos = _arch.get("videos") or {}
    if isinstance(_videos, list):
        # Radist stores submission snapshots as a list. Rows without a published
        # file are telemetry, not site videos.
        _video_items = []
        for _e in _videos:
            if not isinstance(_e, dict):
                raise SystemExit(f"{_path.name} ({_pid}): video row must be an object")
            if not _e.get("yandex_public_key") and not _e.get("file_id"):
                continue
            _tid = str(_e.get("topview_task_id") or _e.get("queue_item_id") or "")
            _video_items.append((_tid, _e))
    elif isinstance(_videos, dict):
        _video_items = list(_videos.items())
    else:
        raise SystemExit(f"{_path.name} ({_pid}): videos must be an object or a list")
    for _tid, _e in _video_items:
        # Key: Topview task id, or a short id for a video made elsewhere (other projects' Yandex uploads).
        if not re.fullmatch(r"[A-Za-z0-9._-]{1,80}", _tid):
            raise SystemExit(f"{_path.name} ({_pid}): bad video key {_tid}")
        try:
            _scene = int(_e.get("scene_id", _e.get("scene")))
        except (TypeError, ValueError):
            _scene = 0
        if _scene <= 0:
            raise SystemExit(f"{_pid} {_tid}: video needs scene_id (or scene)")
        _key = _e.get("yandex_public_key")
        if _key is not None and not _YA_KEY.match(str(_key)):
            raise SystemExit(f"{_pid} {_tid}: yandex_public_key must be a Yandex Disk public link")
        if _key and not str(_e.get("yandex_path") or "").strip():
            raise SystemExit(f"{_pid} {_tid}: yandex_public_key needs yandex_path")
        if _e.get("project") not in (None, _pid):
            raise SystemExit(f"{_pid} {_tid}: project field {_e.get('project')!r} does not match folder")
        if not _key and not re.fullmatch(r"[A-Za-z0-9_-]{15,}", str(_e.get("file_id") or "")):
            raise SystemExit(f"{_pid} {_tid}: video has neither Yandex key nor Drive file_id")
# Status lines (owner 20.10.2026): canon lock, tasks, canon health and self-heal sit once, in the top status panel.
_ctl = html[html.index('<section class="control">'):html.index('<section id="now-view"')]
for required in ('id="canonLockLine"', 'id="inboxList"', 'id="canonHealth"', 'id="selfHeal"'):
    if html.count(required) != 1 or required not in _ctl:
        raise SystemExit("Status line must appear once, in the top status panel: " + required)

# Owner site panel and extra pages (18.10.2026): queue, lock, inbox, canon health, film order, reference buttons.
for page in ("film.html", "references.html"):
    ptxt = (root / page).read_text(encoding="utf-8")
    pjs = "\n".join(re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>", ptxt, re.S | re.I))
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as f:
        f.write(pjs); pname = f.name
    pp = subprocess.run(["node", "--check", pname], text=True, capture_output=True)
    if pp.returncode:
        raise SystemExit(page + ": " + (pp.stderr or pp.stdout))
for required in ('id="pult"', "ops/topview-launch-queue.json", "ops/canon-lock.json", "ops/owner-tasks.json",
                 "canon-health.json", "action:'queue_up'", "'redo_enqueue'", 'href="film.html"', "TO_SELECT("):
    if required not in html:
        raise SystemExit("owner site panel regression: " + required)
film = (root / "film.html").read_text(encoding="utf-8")
for required in ("film-order.json", "action:'queue_add'", "action:'owner_task'"):
    if required not in film:
        raise SystemExit("film.html regression: " + required)
refs = (root / "references.html").read_text(encoding="utf-8")
for required in ("action:'ref_feedback'", "references/reference-review.json",
                 "ops/github-heavy-files.json",
                 "https://cloud-api.yandex.net/v1/disk/public/resources/download?public_key=",
                 'referrerpolicy="no-referrer"'):
    if required not in refs:
        raise SystemExit("references.html regression: " + required)
if "raw.githubusercontent.com/virudik/ai-film-prompts/main/" in refs:
    raise SystemExit("references.html must open full stills from Yandex, not GitHub raw")
heavy_idx_path = root / "ops" / "github-heavy-files.json"
if not heavy_idx_path.is_file():
    raise SystemExit("ops/github-heavy-files.json is required for Yandex originals")
heavy_idx = json.loads(heavy_idx_path.read_text(encoding="utf-8"))
items = heavy_idx.get("items") or {}
if not isinstance(items, dict) or not items:
    raise SystemExit("ops/github-heavy-files.json must list moved originals")
for _rel, _e in items.items():
    _key = _e.get("yandex_public_key")
    if not _YA_KEY.match(str(_key or "")):
        raise SystemExit(f"github-heavy-files {_rel}: yandex_public_key must be a Yandex Disk public link")
    if not str(_e.get("yandex_path") or "").strip():
        raise SystemExit(f"github-heavy-files {_rel}: yandex_public_key needs yandex_path")
    if int(_e.get("size_bytes") or 0) <= 0:
        raise SystemExit(f"github-heavy-files {_rel}: size_bytes missing")
json.loads((root / "film-order.json").read_text(encoding="utf-8"))
print("owner site panel, film.html and references.html ok")


# Several projects (owner decision 20.10.2026): every page loads projects.js first (project switcher and
# per-project data paths); its list matches projects/projects.json; every project folder is consistent.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import projects as _prj  # noqa: E402
pjs_text = (root / "projects.js").read_text(encoding="utf-8")
pc = subprocess.run(["node", "--check", str(root / "projects.js")], text=True, capture_output=True)
if pc.returncode:
    raise SystemExit("projects.js: " + (pc.stderr or pc.stdout))
for page in ("index.html", "film.html", "references.html", "videos.html"):
    ptxt = (root / page).read_text(encoding="utf-8")
    first = re.search(r"<script\b[^>]*>", ptxt)
    if not first or not re.search(r'\bsrc="projects\.js(?:\?[^"<>]*)?"', first.group(0)):
        raise SystemExit(page + ": projects.js must be the first script (it routes data requests per project)")
    if "data-project-switch" not in ptxt:
        raise SystemExit(page + ": project switcher placeholder missing")
for p in _prj.projects(root, include_root=True):
    if f"id:'{p['id']}'" not in pjs_text or p["name"] not in pjs_text:
        raise SystemExit(f"projects.js does not list project {p['id']} from projects/projects.json")
_bad = _prj.validate(root)
if _bad:
    raise SystemExit("projects: " + "; ".join(_bad))
print(f"projects ok: {len(_prj.projects(root, include_root=True))} in the switcher, folders and statuses consistent")
