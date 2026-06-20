from .libaddon.platform import MODULE_ADDON, PLATFORM

CSS_DISABLE_HEATMAP = "nah-disable-heatmap"
CSS_DISABLE_STATS = "nah-disable-stats"
CSS_PLATFORM_PREFIX = "nah-platform"
CSS_MODE_PREFIX = "nah-mode"
CSS_THEME_PREFIX = "nah-theme"
CSS_VIEW_PREFIX = "nah-view"

WEB_BASE = f"/_addons/{MODULE_ADDON}/web"

HTML_MAIN_ELEMENT = """
<style>
.nah-container {{ margin-top: 15px; margin-bottom: 25px; display: flex; flex-direction: column; align-items: center; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
.nah-wrapper {{ background: var(--window-bg, #eaeaea); padding: 12px 15px 8px 15px; border-radius: 6px; border: 1px solid var(--border, #d0d0d0); display: inline-block; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }}
.night_mode .nah-wrapper {{ background: #2a2a2a; border: 1px solid #3a3a3a; box-shadow: 0 1px 3px rgba(0,0,0,0.2); }}

/* NEW BEAUTIFULLY CENTERED FOOTER ALIGNMENT */
.nah-footer {{ display: flex; justify-content: center; flex-wrap: wrap; gap: 20px; align-items: center; margin-top: 12px; padding-top: 10px; border-top: 1px solid var(--border, #ccc); font-size: 13px; color: var(--text-fg, #333); }}
.night_mode .nah-footer {{ border-top: 1px solid #444; color: #ccc; }}

.nah-stats {{ display: flex; gap: 15px; align-items: center; }}
.nah-streak-info {{ opacity: 0.8; }}
.nah-sstats {{ font-weight: bold; }}

/* ADDED A SUBTLE DIVIDER LINE BETWEEN STATS AND CONTROLS */
.nah-controls {{ display: flex; gap: 6px; align-items: center; padding-left: 20px; border-left: 1px solid var(--border, #ccc); }}
.night_mode .nah-controls {{ border-left: 1px solid #444; }}

.nah-btn {{ cursor: pointer; height: 26px; box-sizing: border-box; background: var(--btn-bg, #dcdcdc); border-radius: 4px; padding: 0 10px; font-weight: bold; font-size: 12px; user-select: none; color: var(--text-fg, #333); display: flex; align-items: center; justify-content: center; text-align: center; border: 1px solid transparent; transition: background 0.1s; }}
.night_mode .nah-btn {{ background: #3a3a3a; color: #ccc; }}
.nah-btn:hover {{ background: var(--btn-hover, #bfbfbf); }}
.night_mode .nah-btn:hover {{ background: #4a4a4a; }}
select.nah-btn {{ padding-right: 22px; outline: none; appearance: none; -webkit-appearance: none; background-image: url('data:image/svg+xml;utf8,<svg fill="%23888" height="24" viewBox="0 0 24 24" width="24" xmlns="http://www.w3.org/2000/svg"><path d="M7 10l5 5 5-5z"/></svg>'); background-repeat: no-repeat; background-position: right center; background-size: 16px; }}

.nah-disable-heatmap .nah-heatmap-area {{ display: none; }}
.nah-disable-stats .nah-footer {{ display: none; }}
</style>

<script type="text/javascript" src="{WEB_BASE}/d3.min.js"></script>
<script type="text/javascript" src="{WEB_BASE}/anki-new-added-heatmap.js"></script>
<script>
var nahPlatform = "{PLATFORM}";
var nahNewFinderAPI = false;
</script>

<div class="nah-container {classes}">
    <div class="nah-wrapper">
        {content}
    </div>
</div>
""".replace("{WEB_BASE}", WEB_BASE).replace("{PLATFORM}", PLATFORM)

HTML_HEATMAP = """
<div class="nah-heatmap-area">
    <div id="cal-heatmap-added"></div>
</div>
<script type="text/javascript">
    window.addedHeatmap = new AddedHeatmap({options});
    addedHeatmap.create({data});
</script>
"""

HTML_STREAK = """
<div class="nah-footer">
    <div class="nah-stats">
        <div>
            <span class="nah-streak-info">{label_avg}</span>
            <span title="Average on active days" class="nah-sstats {class_activity_daily_avg}">{text_activity_daily_avg}</span>
        </div>
        <div>
            <span class="nah-streak-info">Longest streak:</span>
            <span class="nah-sstats {class_streak_max}">{text_streak_max}</span>
        </div>
        <div>
            <span class="nah-streak-info">Current streak:</span>
            <span class="nah-sstats {class_streak_cur}">{text_streak_cur}</span>
        </div>
    </div>
    <div class="nah-controls">
        <div title="Go back" onclick="addedHeatmap.onHmNavigate(event, this, 'prev');" class="nah-btn">&lt;</div>
        <div title="Today" onclick="addedHeatmap.onHmHome(event, this);" class="nah-btn">O</div>
        <div title="Go forward" onclick="addedHeatmap.onHmNavigate(event, this, 'next');" class="nah-btn">&gt;</div>
        <div title="Options" onclick="addedHeatmap.onHmOpts(event, this);" class="nah-btn" style="margin-left: 4px;">⚙</div>
        
        <select title="Toggle Mode" class="nah-btn" onchange="pycmd('addhm_settype:' + this.value)">
            <option value="reviews" {sel_reviews}>Reviews</option>
            <option value="added" {sel_added}>New Added</option>
        </select>
    </div>
</div>
"""

HTML_INFO_NODATA = """
<div class="nah-footer">
    <span>No data to show (<span class="linkspan" style="cursor:pointer; text-decoration:underline;" onclick='pycmd("addhm_opts");'>options</span>).</span>
</div>
"""
