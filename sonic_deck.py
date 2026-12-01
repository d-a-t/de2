"""DE3 Sonic Deck (Tuner): dampened tempo controller, bar-quantized time signatures,
and explicit synth layer controls shaped by how the user navigates and interacts with the app."""

SONIC_DECK_HTML = r"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Anton&family=Space+Mono:wght@400;700&display=swap');
* { box-sizing: border-box; }
body {
    margin: 0;
    background: transparent;
    color: #f0f2f5;
    font: 11px 'Space Mono', 'Courier New', monospace;
}
.deck {
    width: 100%;
    max-width: 100%;
    overflow: hidden;
    border: 2px solid #00f5ff;
    background: linear-gradient(145deg, #171d2b, #10131d);
    padding: clamp(7px, 2.5vw, 10px) clamp(8px, 3vw, 12px);
    box-shadow: 4px 4px 0 #ff007f;
    clip-path: polygon(0 0, calc(100% - 22px) 0, 100% 22px, 100% 100%, 22px 100%, 0 calc(100% - 22px));
    position: relative;
}
.deck::before {
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    z-index: 5;
    background: repeating-linear-gradient(0deg, transparent 0 2px, rgba(0, 0, 0, .18) 2px 3px);
}
.hz {
    height: 6px;
    background: repeating-linear-gradient(135deg, #00f5ff 0 8px, #0b0e14 8px 16px);
    margin-bottom: 8px;
}
.eyebrow, .caption {
    color: #00f5ff;
    font-weight: 700;
    letter-spacing: .14em;
    font-size: 9px;
}
.eyebrow {
    display: flex;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
    padding-bottom: 5px;
    border-bottom: 1px solid #343d55;
}
.display {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    flex-wrap: wrap;
    gap: 6px 8px;
    padding: 6px 0 5px;
}
.display strong {
    display: block;
    color: #ffe600;
    font: 400 clamp(22px, 9vw, 32px)/.95 Anton, 'Courier New', monospace;
    text-shadow: 2px 0 #00f5ff, -2px 0 #ff007f;
    white-space: nowrap;
}
.display small {
    color: #8c95ad;
    font-size: 9px;
    letter-spacing: .12em;
    white-space: nowrap;
}
.readout {
    text-align: right;
    line-height: 1.5;
    color: #b9c3d8;
    font-size: 10px;
}
.readout b { color: #ffe600; }

.meter-wrap { margin-bottom: 7px; }
.meter-head {
    display: flex;
    justify-content: space-between;
    font-size: 9px;
    color: #8c95ad;
    margin-bottom: 3px;
}
.meter-bar {
    height: 7px;
    background: #0b0e14;
    border: 1px solid #343d55;
    position: relative;
}
.meter-target {
    position: absolute;
    top: 0;
    bottom: 0;
    width: 3px;
    background: #ff007f;
    left: 0%;
}
.meter-smooth {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #00f5ff, #ffe600);
}

.transport {
    display: grid;
    grid-template-columns: 1.4fr 1fr;
    gap: 6px;
    margin-bottom: 7px;
}
.transport button {
    padding: 7px 6px;
    font-size: clamp(11px, 3.6vw, 13px);
    min-width: 0;
}
.vol-bar {
    background: rgba(11, 14, 20, .72);
    border: 1px solid #2e364f;
    padding: 5px 8px;
    margin-bottom: 7px;
}

.group {
    background: rgba(11, 14, 20, .62);
    border: 1px solid #2e364f;
    border-left: 3px solid #00f5ff;
    padding: 6px 8px;
    margin-bottom: 6px;
}
.group.tempo { border-left-color: #ffe600; }
.group.react { border-left-color: #ff007f; }
.group-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 5px;
    padding-bottom: 3px;
    border-bottom: 1px dashed #2e364f;
}
.group-title {
    font-size: 9px;
    font-weight: 700;
    letter-spacing: .14em;
    color: #00f5ff;
}
.group.tempo .group-title { color: #ffe600; }
.group.react .group-title { color: #ff007f; }
.group-sub {
    font-size: 9px;
    color: #8c95ad;
}

.control {
    padding: 4px 0;
}
.control + .control {
    border-top: 1px solid rgba(46, 54, 79, .55);
}
.control-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 2px 8px;
    margin-bottom: 2px;
    font-size: 10px;
}
.control-head label, .control-head > span:first-child {
    color: #dfe4f0;
}
.control-head span:last-child {
    color: #ffe600;
    font-weight: 700;
    white-space: nowrap;
}
input[type=range] {
    width: 100%;
    accent-color: #ffe600;
    margin: 0;
    cursor: pointer;
}

.toggle-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 5px;
    margin-bottom: 4px;
}
.toggle-pill {
    display: flex;
    align-items: center;
    gap: 6px;
    background: #131826;
    border: 1px solid #343d55;
    padding: 5px 7px;
    color: #dfe4f0;
    font-size: 9.5px;
    cursor: pointer;
    transition: border-color .15s, background .15s;
}
.toggle-pill:hover { border-color: #00f5ff; }
.toggle-pill input {
    accent-color: #ff007f;
    margin: 0;
    cursor: pointer;
}
.link {
    color: #b9c3d8;
    line-height: 1.35;
    font-size: 9.5px;
    cursor: pointer;
}
.link input {
    accent-color: #ff007f;
    vertical-align: middle;
    cursor: pointer;
}
.scroll-params { transition: opacity .2s; }
.scroll-params.is-off { opacity: .45; }

button {
    cursor: pointer;
    border: 2px solid #ffe600;
    background: #0b0e14;
    color: #ffe600;
    padding: 6px;
    font: 400 13px Anton, 'Courier New', monospace;
    letter-spacing: .08em;
    transform: skewX(-6deg);
}
button:hover, button[aria-pressed=true] {
    background: #ffe600;
    color: #0b0e14;
}
button:focus-visible, input:focus-visible, select:focus-visible {
    outline: 2px solid #00f5ff;
    outline-offset: 2px;
}

.sig-row {
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 4px;
    margin-top: 3px;
}
.sig-row button {
    border: 1px solid #343d55;
    color: #b9c3d8;
    font: 700 9px 'Space Mono', monospace;
    padding: 4px 2px;
    transform: none;
    text-align: center;
}
.sig-row button[aria-pressed=true] {
    border-color: #ff007f;
    background: #ff007f;
    color: #fff;
}
.sig-row button.auto-using {
    border-color: #00f5ff;
    background: #00f5ff;
    color: #0b0e14;
    box-shadow: 0 0 8px rgba(0, 245, 255, .45);
}

.layers {
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 4px;
    margin-top: 3px;
}
.layers button {
    grid-column: span 2;
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 4px;
    border: 1px solid #343d55;
    color: #b9c3d8;
    text-align: left;
    font: 700 9px 'Space Mono', 'Courier New', monospace;
    padding: 6px 6px 7px;
    transform: none;
}
.layers button:nth-child(n+4) {
    grid-column: span 3;
}
.layers button[aria-pressed=true] {
    border-color: #00f5ff;
    background: #00f5ff;
    color: #0b0e14;
}
.layers button .l-name {
    white-space: nowrap;
}
.layers button .l-pct {
    font-size: 8px;
    opacity: .78;
    white-space: nowrap;
}
.layers button .lvol-hit {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 11px;
    cursor: ew-resize;
    z-index: 2;
}
.layers button .lvol-track {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 4px;
    background: rgba(11, 14, 20, .82);
    opacity: 0;
    transition: opacity .15s ease;
    pointer-events: none;
}
.layers button:hover .lvol-track,
.layers button.vol-active .lvol-track {
    opacity: 1;
}
.layers button .lvol-fill {
    display: block;
    height: 100%;
    width: 100%;
    background: linear-gradient(90deg, #ff007f, #ffe600);
    box-shadow: 0 0 6px rgba(255, 230, 0, .65);
}

.sheet-row {
    display: flex;
    gap: 5px;
    align-items: center;
    margin-top: 2px;
    width: 100%;
    max-width: 100%;
    overflow: hidden;
}
.sheet-select {
    flex: 1 1 0;
    min-width: 0;
    width: 100%;
    max-width: 100%;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    background: #131826;
    color: #ffe600;
    border: 1px solid #343d55;
    padding: 4px 6px;
    font: 700 10px 'Space Mono', monospace;
    outline: none;
}
.sheet-select:focus { border-color: #00f5ff; }
.sheet-next {
    flex: 0 0 auto;
    white-space: nowrap;
    border: 1px solid #00f5ff;
    color: #00f5ff;
    background: #131826;
    padding: 4px 8px;
    font: 700 9px 'Space Mono', monospace;
    transform: none;
}
.sheet-next:hover {
    background: #00f5ff;
    color: #0b0e14;
}
.sheet-meta {
    display: flex;
    justify-content: space-between;
    gap: 6px;
    font-size: 9px;
    color: #8c95ad;
    margin-top: 3px;
    white-space: nowrap;
    overflow: hidden;
}
.sheet-meta span:first-child {
    overflow: hidden;
    text-overflow: ellipsis;
}
.sheet-meta b { color: #00f5ff; }

.status {
    min-height: 26px;
    margin-top: 4px;
    padding-top: 5px;
    border-top: 1px solid #2e364f;
    color: #8c95ad;
    font-size: 9px;
    line-height: 1.4;
    letter-spacing: .04em;
}
.status #state { color: #ffe600; }
.status #hint { color: #00f5ff; }
@media (max-width: 290px) {
    .deck {
        clip-path: polygon(0 0, calc(100% - 14px) 0, 100% 14px, 100% 100%, 14px 100%, 0 calc(100% - 14px));
    }
    .sig-row { grid-template-columns: repeat(3, 1fr); }
    .layers { grid-template-columns: repeat(2, 1fr); }
    .layers button { grid-column: span 1; }
    .layers button:nth-child(n+4) { grid-column: span 1; }
    .layers button:nth-child(5) { grid-column: 1 / -1; }
    #base-lerp-mode { max-width: 86px !important; font-size: 9px; }
}
@media (max-width: 250px) {
    .transport { grid-template-columns: 1fr; }
    .toggle-grid { grid-template-columns: 1fr; }
    .readout { text-align: left; }
}
@media (prefers-reduced-motion: reduce) {
    * { animation: none !important; }
}
</style>
</head>
<body>
<div class="deck">
  <div class="hz"></div>
  <div class="eyebrow"><span>SONIC DECK TUNER</span><span id="chord-lbl">AM9 // 4/4</span></div>
  <div class="display">
    <div><small>CURRENT TEMPO</small><strong><span id="bpm">076</span><small> BPM</small></strong></div>
    <div class="readout">
      <div>METER <b id="meter-lbl">4/4 · 1/8</b></div>
      <div>TARGET <b id="target-bpm">076</b> · <b id="pace">IDLE</b></div>
      <div>SESSION <b id="timer">00:00</b> · <b id="view-lbl">FEED</b></div>
    </div>
  </div>
  <div class="meter-wrap">
    <div class="meter-head"><span>ACTUAL vs TARGET BPM</span><span id="shifts-ignored">SHIFTS FILTERED: 0</span></div>
    <div class="meter-bar"><div class="meter-smooth" id="meter-smooth"></div><div class="meter-target" id="meter-target"></div></div>
  </div>

  <div class="transport">
    <button id="power" type="button" data-label="SESSION POWER" data-hint="Start, pause, or resume the live synthesizer session.">&#9654; START SESSION</button>
    <button id="reset" type="button" data-label="RESET DECK" data-hint="Stop audio and reset all Sonic Deck settings, layers, sheet, and timer to defaults.">&#8634; RESET</button>
  </div>
  <div class="vol-bar" data-label="MASTER VOLUME" data-hint="Overall output volume of the synth and UI sounds.">
    <div class="control-head"><label for="vol">MASTER VOLUME</label><span><output id="vol-value">70</output>%</span></div>
    <input id="vol" type="range" min="0" max="100" step="1" value="70" aria-label="Master volume">
  </div>

  <div class="group">
    <div class="group-head">
      <span class="group-title">1 // MUSIC &amp; METER</span>
      <label class="link" data-label="AUTO-SHEET" data-hint="Automatically switch YAML music sheets by scroll pace, reading, or page."><input id="auto-sample" type="checkbox" checked> AUTO-SHEET</label>
    </div>
    <div class="control" data-label="MUSIC SHEET" data-hint="Pick a YAML music sheet sample or cycle to the next track.">
      <div class="sheet-row">
        <select id="sheet-select" class="sheet-select" aria-label="Select music sheet sample"></select>
        <button id="next-sheet" class="sheet-next" type="button">NEXT &#9656;</button>
      </div>
      <div class="sheet-meta"><span id="sheet-mood">MOOD: AMBIENT</span><span id="sheet-arp">ARP: <b id="arp-lbl">UP</b></span></div>
    </div>
    <div class="control" data-label="TIME SIGNATURE" data-hint="AUTO adapts time signature to page &amp; pace; click a meter to lock it on the next bar.">
      <div class="control-head"><span>TIME SIGNATURE</span><span id="meter-mode-lbl" style="color:#ff007f;font-size:9px">AUTO (USAGE)</span></div>
      <div class="sig-row">
        <button type="button" data-sig="AUTO" aria-pressed="true">AUTO</button>
        <button type="button" data-sig="4/4" aria-pressed="false">4/4</button>
        <button type="button" data-sig="3/4" aria-pressed="false">3/4</button>
        <button type="button" data-sig="6/8" aria-pressed="false">6/8</button>
        <button type="button" data-sig="5/4" aria-pressed="false">5/4</button>
        <button type="button" data-sig="7/8" aria-pressed="false">7/8</button>
      </div>
    </div>
    <div class="control" data-label="INSTRUMENT LAYERS" data-hint="Click button to mute/unmute; hover bottom outline to drag volume or use mouse wheel.">
      <div class="control-head"><span>INSTRUMENT LAYERS</span><span style="color:#00f5ff;font-size:9px">HOVER BAR = VOL</span></div>
      <div class="layers">
        <button type="button" data-layer="pad" aria-pressed="true"><span class="l-name">&#10022; PAD</span><span class="l-pct">50%</span><span class="lvol-hit"><span class="lvol-track"><i class="lvol-fill" style="width:50%"></i></span></span></button>
        <button type="button" data-layer="bass" aria-pressed="true"><span class="l-name">&#9644; BASS</span><span class="l-pct">100%</span><span class="lvol-hit"><span class="lvol-track"><i class="lvol-fill" style="width:100%"></i></span></span></button>
        <button type="button" data-layer="beat" aria-pressed="true"><span class="l-name">&#9673; BEAT</span><span class="l-pct">100%</span><span class="lvol-hit"><span class="lvol-track"><i class="lvol-fill" style="width:100%"></i></span></span></button>
        <button type="button" data-layer="keys" aria-pressed="true"><span class="l-name">&#9834; KEYS</span><span class="l-pct">100%</span><span class="lvol-hit"><span class="lvol-track"><i class="lvol-fill" style="width:100%"></i></span></span></button>
        <button type="button" data-layer="melody" aria-pressed="true"><span class="l-name">&#9835; MELODY</span><span class="l-pct">100%</span><span class="lvol-hit"><span class="lvol-track"><i class="lvol-fill" style="width:100%"></i></span></span></button>
      </div>
    </div>
  </div>

  <div class="group tempo">
    <div class="group-head">
      <span class="group-title">2 // TEMPO &amp; SMOOTHING</span>
      <span class="group-sub">PACING</span>
    </div>
    <div class="control" data-label="BASE TEMPO" data-hint="Resting base BPM before scrolling or sheet changes adjust it.">
      <div class="control-head"><label for="manual">BASE TEMPO</label><span><output id="manual-value">76</output> BPM</span></div>
      <input id="manual" type="range" min="55" max="165" value="76" aria-label="Base tempo in beats per minute">
    </div>
    <div class="control" data-label="SHEET TRANSITION" data-hint="How smoothly Base Tempo glides when switching to a new sheet (duration + curve).">
      <div class="control-head"><label for="base-lerp-dur">SHEET TRANSITION</label><span><output id="base-lerp-value">1.8</output> sec</span></div>
      <div class="sheet-row" style="margin-top:1px">
        <input id="base-lerp-dur" type="range" min="0.0" max="6.0" step="0.2" value="1.8" style="flex:1 1 0;min-width:0" aria-label="Base tempo lerp duration in seconds">
        <select id="base-lerp-mode" class="sheet-select" style="flex:0 0 auto;width:auto;max-width:104px" aria-label="Base tempo lerp interpolation method">
          <option value="smoothstep">SMOOTHSTEP</option>
          <option value="linear">LINEAR</option>
          <option value="easeOut">EASE-OUT</option>
          <option value="easeInOut">EASE-IN-OUT</option>
          <option value="exponential">EXPONENTIAL</option>
        </select>
      </div>
    </div>
    <div class="control" data-label="TEMPO DAMPING" data-hint="How gently current BPM catches up to Target BPM (higher = smoother glide).">
      <div class="control-head"><label for="smoothing">TEMPO DAMPING</label><span><output id="smoothing-value">0.6</output> sec</span></div>
      <input id="smoothing" type="range" min="0.0" max="4.0" step="0.1" value="0.6" aria-label="Tempo smoothing duration in seconds">
    </div>
  </div>

  <div class="group react">
    <div class="group-head">
      <span class="group-title">3 // FEED REACTIVITY</span>
      <span class="group-sub" id="react-mode-lbl">SCROLL + SFX ON</span>
    </div>
    <div class="toggle-grid">
      <label class="toggle-pill" data-label="SCROLL TEMPO" data-hint="When enabled, scrolling the feed or comments pushes Target BPM higher."><input id="scroll-link" type="checkbox" checked> SCROLL TEMPO</label>
      <label class="toggle-pill" data-label="UI / FEED SFX" data-hint="Plays tuned synth chimes when clicking cards, buttons, or voting."><input id="interact-sfx" type="checkbox" checked> UI / FEED SFX</label>
    </div>
    <div class="scroll-params" id="scroll-params">
      <div class="control" data-label="SCROLL SENSITIVITY" data-hint="Scroll speed (px/s) needed to reach max tempo boost and fast sheets.">
        <div class="control-head"><label for="threshold">SCROLL SENSITIVITY</label><span><output id="threshold-value">380</output> px/s</span></div>
        <input id="threshold" type="range" min="120" max="1400" step="20" value="380" aria-label="Fast scroll threshold in pixels per second">
      </div>
      <div class="control" data-label="MAX SCROLL BOOST" data-hint="Maximum extra BPM added to Target BPM during fast scrolling.">
        <div class="control-head"><label for="lift">MAX SCROLL BOOST</label><span>+<output id="lift-value">28</output> BPM</span></div>
        <input id="lift" type="range" min="0" max="50" step="1" value="28" aria-label="Maximum tempo increase from scrolling">
      </div>
    </div>
  </div>

  <div class="status">
    <div id="state">READY // BAR-SYNCED METER &amp; DAMPENED TEMPO</div>
    <div id="sensor">FEED + SELECT* LINKED // SHIFT-GUARDED</div>
  </div>
</div>
<script>
(() => {
    const $ = id => document.getElementById(id);
    __VIZ_BRIDGE__
    const ctxState = { context: null, master: null, layers: {}, padOscs: [], padFilter: null, padLfo: null, running: false };
    const layerOn = { pad: true, bass: true, beat: true, keys: true, melody: true };
    const layerVol = { pad: 50, bass: 100, beat: 100, keys: 100, melody: 100 };

    // converting note names like "Bb2" or "C#4" into raw Hz so Web Audio doesn't cry.
    // formula is just standard equal temperament around A4 = 440Hz, nothing fancy,
    // just me praying I didn't mess up the sharp/flat offsets at 3am.
    const NOTE_OFFSETS = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
    function noteToHz(n) {
        if (typeof n === "number") return n;
        if (!n || typeof n !== "string") return null;
        const m = n.trim().match(/^([A-Ga-g])([#b]?)(-?\d)$/);
        if (!m) return 220;
        let semi = NOTE_OFFSETS[m[1].toUpperCase()];
        if (m[2] === "#") semi += 1;
        if (m[2] === "b") semi -= 1;
        const oct = parseInt(m[3], 10);
        const midi = (oct + 1) * 12 + semi;
        return 440 * Math.pow(2, (midi - 69) / 12);
    }

    // hydrating all the YAML music sheets passed in from Python.
    // each sheet brings its own BPM, meter, swing, LPF cutoff, arp pattern,
    // instrument presets, per-layer mix volumes, and chord progression bars.
    const RAW_SHEETS = __SHEETS_DATA__;
    const SHEETS = RAW_SHEETS.map(s => ({
        id: s.id || "sheet",
        title: s.title || "Untitled",
        artist: s.artist || "Custom",
        mood: (s.mood || "ambient").toUpperCase(),
        views: (s.views || []).map(v => v.toUpperCase()),
        subreddits: (s.subreddits || []).map(x => x.toLowerCase()),
        bpm: Number(s.bpm || 88),
        meter: s.meter || "4/4",
        swing: Number(s.swing || 0.04),
        cutoff: Number(s.cutoff || 950),
        arpMode: (s.arp_mode || "up").toLowerCase(),
        instruments: Object.assign({ pad: "warm_pad", bass: "sub_sine", keys: "rhodes_ep", melody: "soft_lead" }, s.instruments || {}),
        volumes: Object.assign({ pad: 50, bass: 100, beat: 100, keys: 100, melody: 100 }, s.volumes || {}),
        drums: s.drums || { kicks: [0, 8], snares: [4, 12], hats: [0, 2, 4, 6, 8, 10, 12, 14] },
        bars: (s.bars || []).map(b => ({
            name: b.name || "CHORD",
            bass: noteToHz(b.bass) || 65.41,
            pad: (b.pad || ["A3", "C#4", "E4", "G#4"]).map(noteToHz).filter(Boolean),
            keys: (b.keys || ["E4", "G#4", "B4", "C#5"]).map(noteToHz).filter(Boolean),
            melody: (b.melody || []).map(n => n ? noteToHz(n) : null)
        }))
    }));

    let activeSheetIdx = 0;
    let PROGRESSION = SHEETS[0].bars;

    // 16th-note step grids for each time signature.
    // kicks/snares/hats are step indices where drums fire; accent marks strong beats
    // where keys/bass get a little extra emphasis so odd meters like 5/4 & 7/8 still groove.
    const METERS = {
        "4/4": { steps: 16, kicks: [0, 6, 10], snares: [4, 12], hats: [0, 2, 4, 6, 8, 10, 12, 14], accent: [0, 8] },
        "3/4": { steps: 12, kicks: [0, 6], snares: [4, 8], hats: [0, 2, 4, 6, 8, 10], accent: [0, 4] },
        "6/8": { steps: 12, kicks: [0, 6], snares: [3, 9], hats: [0, 2, 4, 6, 8, 10], accent: [0, 6] },
        "5/4": { steps: 10, kicks: [0, 6], snares: [3, 8], hats: [0, 2, 3, 5, 6, 8, 9], accent: [0, 3, 6] },
        "7/8": { steps: 14, kicks: [0, 4, 8, 11], snares: [6, 12], hats: [0, 2, 4, 6, 8, 10, 12], accent: [0, 4, 8] }
    };

    let baseBpm = SHEETS[0].bpm || 76;
    let baseLerpStart = baseBpm;
    let baseLerpTarget = baseBpm;
    let baseLerpStartAt = performance.now();
    let smoothBpm = baseBpm;
    let scrollVelocity = 0;
    let lastScrollAt = 0;
    let lastInputAt = 0;
    let lastTickAt = performance.now();
    let nextBeatAt = 0;
    let stepInBar = 0;
    let barCount = 0;
    let sigSetting = "AUTO";
    let activeMeter = SHEETS[0].meter || "4/4";
    let pendingMeter = activeMeter;
    let activeView = "FEED";
    let elapsed = 0;
    let startedAt = 0;
    let sensorAttached = false;
    let feedEl = null;
    let lastScrollTop = 0;
    let lastScrollHeight = 0;
    let shiftsFiltered = 0;
    let interactCount = 0;
    let lastKeyAt = 0;
    let lastSheetSwitchAt = 0;
    let readingFocusUntil = 0;
    let intermissionUntil = 0;
    let lastSpoolActive = false;
    let intermissionPendingReturn = false;
    let preIntermissionSheetIdx = 0;

    // switches sheets when you click to a different app tab (FEED, NOTEPAD, SETTINGS, etc.)
    // unless the current sheet already lists that view, because constantly restarting tracks is annoying.
    function selectSheetByView(viewName) {
        if (!$("auto-sample") || !$("auto-sample").checked) return false;
        const v = (viewName || "").toUpperCase();
        if (SHEETS[activeSheetIdx] && SHEETS[activeSheetIdx].views.includes(v)) {
            return false; // Current sheet already fits this page
        }
        const matches = SHEETS
            .map((sh, i) => ({ sh, i }))
            .filter(x => x.sh.views.includes(v));
        if (!matches.length) return false;
        const chosen = matches[Math.floor(Math.random() * matches.length)];
        if (chosen && chosen.i !== activeSheetIdx) {
            lastSheetSwitchAt = performance.now();
            selectSheet(chosen.i, "PAGE: " + v);
            return true;
        }
        return false;
    }

    // picks a random sheet matching a BPM window + mood list (ignoring intermission/loading tracks).
    // if the current sheet already qualifies, we stay put so the music doesn't have ADHD.
    function pickRandomSheetInRange(minBpm, maxBpm, preferredMoods) {
        let candidates = SHEETS
            .map((sh, i) => ({ sh, i }))
            .filter(x => x.sh.mood !== "LOADING" && x.sh.mood !== "INTERMISSION")
            .filter(x => x.sh.bpm >= minBpm && x.sh.bpm <= maxBpm);
        if (!candidates.length) return -1;
        if (preferredMoods && preferredMoods.length) {
            const moodMatched = candidates.filter(x => preferredMoods.includes(x.sh.mood));
            if (moodMatched.length) candidates = moodMatched;
        }
        // Stick to the current sheet as long as it already fits the condition
        if (candidates.some(x => x.i === activeSheetIdx)) {
            return activeSheetIdx;
        }
        return candidates[Math.floor(Math.random() * candidates.length)].i;
    }

    // when the user hits "LOAD NEXT SIDE" and the cassette spool animation plays,
    // swap to a brief LOADING/INTERMISSION sheet for ~4.5s, then hand back to the feed.
    function triggerIntermissionSheet(reasonLabel) {
        if ($("auto-sample") && !$("auto-sample").checked) return false;
        const pool = SHEETS
            .map((sh, i) => ({ sh, i }))
            .filter(x => x.sh.mood === "LOADING" || x.sh.mood === "INTERMISSION");
        if (!pool.length) return false;
        const cur = SHEETS[activeSheetIdx];
        if (cur && cur.mood !== "LOADING" && cur.mood !== "INTERMISSION") {
            preIntermissionSheetIdx = activeSheetIdx;
        }
        const choices = pool.length > 1 ? pool.filter(x => x.i !== activeSheetIdx) : pool;
        const chosen = choices[Math.floor(Math.random() * choices.length)];
        lastSheetSwitchAt = performance.now();
        intermissionUntil = performance.now() + 4500;
        intermissionPendingReturn = true;
        selectSheet(chosen.i, reasonLabel || "INTERMISSION // NEXT SIDE");
        return true;
    }

    function resumeFeedAfterIntermission(reasonLabel) {
        intermissionUntil = 0;
        intermissionPendingReturn = false;
        if ($("auto-sample") && !$("auto-sample").checked) return false;
        const feedPool = SHEETS
            .map((sh, i) => ({ sh, i }))
            .filter(x => x.sh.mood !== "LOADING" && x.sh.mood !== "INTERMISSION")
            .filter(x => ["AMBIENT", "LOFI", "DREAMY", "CALM", "NOSTALGIC", "UPLIFTING"].includes(x.sh.mood) || x.sh.views.includes("FEED"));
        const fallbackPool = SHEETS
            .map((sh, i) => ({ sh, i }))
            .filter(x => x.sh.mood !== "LOADING" && x.sh.mood !== "INTERMISSION");
        const pool = feedPool.length ? feedPool : fallbackPool;
        if (!pool.length) return false;
        const fresh = pool.length > 1 ? pool.filter(x => x.i !== preIntermissionSheetIdx && x.i !== activeSheetIdx) : pool;
        const pickFrom = fresh.length ? fresh : pool;
        const chosen = pickFrom[Math.floor(Math.random() * pickFrom.length)];
        lastSheetSwitchAt = performance.now();
        selectSheet(chosen.i, reasonLabel || "NEW POSTS LOADED");
        return true;
    }

    // watches scroll speed & reading state on the FEED tab to auto-DJ between chill ambient
    // (when idle/reading), mid-tempo lofi (cruising), and fast cyber/breakbeat (doomscrolling).
    function evaluateAdaptiveSheet(activeVelocity, threshold) {
        if (!$("auto-sample") || !$("auto-sample").checked) return;
        if (activeView !== "FEED" || lastDetectedAtm) return;
        const scrollTempoOn = !$("scroll-link") ? false : $("scroll-link").checked;
        const now = performance.now();
        if (now < intermissionUntil) return;
        if (now - lastSheetSwitchAt < 500) return;

        let targetIdx = -1;
        let reason = "";
        if (scrollTempoOn && activeVelocity >= threshold) {
            targetIdx = pickRandomSheetInRange(118, 200, ["CYBER", "BREAKBEAT"]);
            reason = "FAST SCROLL";
        } else if (now < readingFocusUntil || (scrollTempoOn && (now - lastScrollAt >= 320) && activeVelocity < 25)) {
            const cur = SHEETS[activeSheetIdx];
            if (now < readingFocusUntil || !cur || ["CYBER", "BREAKBEAT"].includes(cur.mood)) {
                targetIdx = pickRandomSheetInRange(50, 96, ["AMBIENT", "CALM", "LOFI"]);
                reason = now < readingFocusUntil ? "READING POST" : "SCROLL IDLE";
            }
        } else if (scrollTempoOn && activeVelocity >= 25 && activeVelocity < threshold * 0.55) {
            targetIdx = pickRandomSheetInRange(77, 115, ["LOFI", "DREAMY", "EXPERIMENTAL", "NOSTALGIC"]);
            reason = "SLOW SCROLL";
        }

        if (targetIdx !== -1 && targetIdx !== activeSheetIdx) {
            lastSheetSwitchAt = now;
            selectSheet(targetIdx, reason);
        }
    }

    function populateSheetSelect() {
        const sel = $("sheet-select");
        if (!sel) return;
        sel.innerHTML = "";
        SHEETS.forEach((sh, i) => {
            const opt = document.createElement("option");
            opt.value = String(i);
            opt.textContent = (i + 1) + ". " + sh.title + " (" + sh.bpm + " BPM)";
            sel.appendChild(opt);
        });
        sel.value = String(activeSheetIdx);
    }

    // easing curves for gliding Base Tempo when switching sheets so it feels like
    // a tape deck changing speed instead of snapping abruptly between BPMs.
    function easeLerp(t, mode) {
        const x = Math.max(0, Math.min(1, t));
        if (mode === "linear") return x;
        if (mode === "easeOut") return 1 - Math.pow(1 - x, 2);
        if (mode === "easeInOut") return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
        if (mode === "exponential") return x >= 1 ? 1 : 1 - Math.pow(2, -10 * x);
        return x * x * (3 - 2 * x); // smoothstep
    }

    function selectSheet(idx, reason) {
        if (!SHEETS.length) return;
        activeSheetIdx = ((idx % SHEETS.length) + SHEETS.length) % SHEETS.length;
        const sh = SHEETS[activeSheetIdx];
        PROGRESSION = sh.bars;
        if (reason === null) {
            baseBpm = sh.bpm;
            baseLerpStart = sh.bpm;
            baseLerpTarget = sh.bpm;
            $("manual").value = Math.round(baseBpm);
            $("manual-value").textContent = String(Math.round(baseBpm));
        } else {
            baseLerpStart = baseBpm;
            baseLerpTarget = sh.bpm;
            baseLerpStartAt = performance.now();
        }
        if (sigSetting === "AUTO") {
            pendingMeter = sh.meter || "4/4";
        }
        if ($("sheet-select")) $("sheet-select").value = String(activeSheetIdx);
        const inst = sh.instruments || {};
        const vols = sh.volumes || { pad: 50, bass: 100, beat: 100, keys: 100, melody: 100 };
        ["pad", "bass", "beat", "keys", "melody"].forEach(name => {
            layerVol[name] = Math.max(0, Math.min(100, Number(vols[name] ?? (name === "pad" ? 50 : 100))));
            syncLayerButtonUI(name);
            setLayerGain(name, computeLayerGain(name));
        });
        const shortInst = [inst.pad, inst.bass, inst.keys, inst.melody].map(x => (x || "").split("_")[0].toUpperCase()).join("/");
        if ($("sheet-mood")) $("sheet-mood").textContent = sh.mood + " · " + shortInst;
        if ($("arp-lbl")) $("arp-lbl").textContent = sh.arpMode.toUpperCase();
        if (ctxState.context) {
            const nowT = ctxState.context.currentTime;
            if (ctxState.padFilter) {
                ctxState.padFilter.frequency.setTargetAtTime(Math.min(820, sh.cutoff || 720), nowT, 0.08);
            }
            applyPadInstrument(inst.pad);
            const firstPad = PROGRESSION[barCount % PROGRESSION.length].pad;
            ctxState.padOscs.forEach((osc, i) => {
                osc.frequency.setTargetAtTime(firstPad[i % firstPad.length], nowT, 0.06);
            });
        }
        if (reason) {
            $("state").textContent = "SHEET: " + sh.title.toUpperCase() + " (" + reason + ")";
        }
    }

    function computeLayerGain(name) {
        if (!layerOn[name]) return 0;
        const base = name === "pad" ? 0.24 : (name === "melody" ? 0.36 : 0.45);
        const pct = Math.max(0, Math.min(100, layerVol[name] ?? 100));
        return base * (pct / 100);
    }

    function syncLayerButtonUI(name) {
        const btn = document.querySelector('[data-layer="' + name + '"]');
        if (!btn) return;
        const pct = Math.round(layerVol[name] ?? 100);
        btn.setAttribute("aria-pressed", String(layerOn[name]));
        const pctEl = btn.querySelector(".l-pct");
        if (pctEl) pctEl.textContent = pct + "%";
        const fillEl = btn.querySelector(".lvol-fill");
        if (fillEl) fillEl.style.width = pct + "%";
    }

    function setLayerGain(name, value) {
        const gain = ctxState.layers[name];
        if (gain && ctxState.context) {
            gain.gain.setTargetAtTime(value, ctxState.context.currentTime, 0.08);
        }
    }

    // boots up the whole Web Audio graph once the user finally clicks a button (browser autoplay rules, sigh).
    // signal chain: 5 layer gain buses -> master gain -> dynamics compressor (saves laptop speakers) -> destination.
    // also spins up the continuous 5-oscillator pad + low-pass filter + 0.14 Hz breathing LFO.
    function initializeAudio() {
        if (ctxState.context) return;
        let AudioContextClass = null;
        try { AudioContextClass = window.parent.AudioContext || window.parent.webkitAudioContext; } catch (e) {}
        AudioContextClass = AudioContextClass || window.AudioContext || window.webkitAudioContext;
        if (!AudioContextClass) {
            $("state").textContent = "WEB AUDIO UNAVAILABLE IN THIS BROWSER";
            return;
        }
        const context = new AudioContextClass();
        const master = context.createGain();
        // gentle 4.2kHz low-pass warmth filter to round off harsh digital edges before compression
        const warmthFilter = context.createBiquadFilter();
        warmthFilter.type = "lowpass";
        warmthFilter.frequency.value = 4200;
        warmthFilter.Q.value = 0.5;
        const compressor = context.createDynamicsCompressor();
        master.gain.value = (Number($("vol").value) / 100) * 0.28;
        master.connect(warmthFilter);
        warmthFilter.connect(compressor);
        compressor.connect(context.destination);
        ctxState.context = context;
        ctxState.master = master;
        ensureParentVisualizer(context, compressor);

        ["pad", "bass", "beat", "keys", "melody"].forEach(name => {
            const gain = context.createGain();
            gain.gain.value = computeLayerGain(name);
            gain.connect(master);
            ctxState.layers[name] = gain;
        });

        const padFilter = context.createBiquadFilter();
        padFilter.type = "lowpass";
        padFilter.frequency.value = Math.min(820, SHEETS[activeSheetIdx].cutoff || 720);
        padFilter.Q.value = 0.75;
        padFilter.connect(ctxState.layers.pad);
        ctxState.padFilter = padFilter;

        // Subtle breathing LFO on the pad low-pass filter
        const lfo = context.createOscillator();
        const lfoGain = context.createGain();
        lfo.frequency.value = 0.14;
        lfoGain.gain.value = 90;
        lfo.connect(lfoGain);
        lfoGain.connect(padFilter.frequency);
        lfo.start();
        ctxState.padLfo = lfo;

        const padNotes = PROGRESSION[0].pad;
        for (let index = 0; index < 5; index++) {
            const freq = padNotes[index % padNotes.length];
            const oscillator = context.createOscillator();
            const gain = context.createGain();
            oscillator.type = "sine";
            oscillator.frequency.value = freq;
            gain.gain.value = index === 0 ? 0.075 : 0.035;
            oscillator.connect(gain);
            gain.connect(padFilter);
            oscillator.start();
            ctxState.padOscs.push(oscillator);
        }
        applyPadInstrument((SHEETS[activeSheetIdx].instruments || {}).pad);
    }

    // re-voices the 5 continuously-running pad oscillators without stopping them,
    // tweaking waveform shapes (sine vs triangle), cent detuning, and filter resonance (Q):
    // - warm_pad:     soft sine/triangle stack with tiny ±3..5 cent chorus detune (cozy lo-fi blanket)
    // - glass_choir:  pure sines with ±1200 cent (±1 octave) voices & higher Q (icy, airy cathedral halo)
    // - tape_strings: triangle-heavy with wider ±8..12 cent detune (wobbly VHS string ensemble)
    // - organ_swell:  adds +1200 (octave) & +1902 (octave+fifth) harmonics (warm drawbar organ vibe)
    // - dream_bell:   detuned fifth (+702c) & octave (+1204c) shimmer with resonant Q=1.7 (sparkly ambient pad)
    function applyPadInstrument(padType) {
        if (!ctxState.padOscs.length || !ctxState.context) return;
        const p = padType || "warm_pad";
        const profiles = {
            warm_pad: { types: ["sine", "sine", "sine", "sine", "sine"], detunes: [0, -2, 2, -4, 4], q: 0.75 },
            glass_choir: { types: ["sine", "sine", "sine", "sine", "sine"], detunes: [0, 3, -3, -1200, 702], q: 0.85 },
            tape_strings: { types: ["sine", "sine", "triangle", "sine", "sine"], detunes: [0, -5, 5, -8, 8], q: 0.80 },
            organ_swell: { types: ["sine", "sine", "triangle", "sine", "sine"], detunes: [0, -1200, 0, 702, -5], q: 0.70 },
            dream_bell: { types: ["sine", "sine", "sine", "sine", "triangle"], detunes: [0, 4, -4, 702, -1200], q: 0.90 },
            velvet_cloud: { types: ["sine", "sine", "sine", "sine", "sine"], detunes: [0, -2, 2, -4, -1200], q: 0.65 },
            amber_drone: { types: ["sine", "sine", "triangle", "sine", "sine"], detunes: [0, -1200, 3, -3, 702], q: 0.70 }
        };
        const prof = profiles[p] || profiles.warm_pad;
        const nowT = ctxState.context.currentTime;
        if (ctxState.padFilter) ctxState.padFilter.Q.setTargetAtTime(prof.q, nowT, 0.12);
        ctxState.padOscs.forEach((osc, i) => {
            osc.type = prof.types[i % prof.types.length];
            osc.detune.setTargetAtTime(prof.detunes[i % prof.detunes.length], nowT, 0.12);
        });
    }

    // triggers a single one-shot note for bass, keys, or melody using whatever instrument preset
    // the current YAML sheet asked for. all built from raw Web Audio oscillators/filters/noise
    // because importing 500MB of soundfonts for a Streamlit app would be unhinged:
    //
    // BASSES (low-end anchor, 1-2 octaves below chords):
    // - tape_bass / acid_saw / reese_bass: triangle body swept through a closing low-pass filter (480Hz -> 140Hz) + sub-octave sine underneath
    // - mellow_sub:   clean sine fundamental + gentle 2nd harmonic triangle transient (pillowy sub bass)
    // - fm_pluck:     triangle with a subtle downward pitch droop + 40ms 2x sine click (tight synth pluck)
    // - upright_warm: acoustic-ish triangle body + short 50ms octave woody thump
    // - (default sub_sine): pure, unadorned sine wave for maximum sub weight
    //
    // KEYS (arpeggiated chord voicings):
    // - felt_piano / synth_clav: low-passed triangle (capped at 1350Hz so it sounds muffled like felt hammers) + soft sub-octave body thump
    // - kalimba_ep / chiptune_sq: sine tone + tiny 35ms 3rd-harmonic triangle tine ping
    // - pluck_harp:   triangle string body + 70ms 2x sine pluck overtone
    // - bell_fm:      long-tail sine fundamental + slower-decaying octave sine shimmer
    // - (default rhodes_ep): warm triangle fundamental + 2x sine bell-tine overtone
    //
    // MELODY (top-line hooks):
    // - flute_air:    soft sine note + 55ms high-passed white noise puff (3200Hz) to fake breathy airiness
    // - muted_horn / brass_saw: triangle opening *up* through a low-pass filter (420Hz -> 1150Hz) for a brassy swell
    // - music_box / chip_lead: delicate sine + octave overtone sparkle
    // - marimba_bell: punchy sine + ultra-short 28ms 4x harmonic mallet knock
    // - (default soft_lead): detuned triangle + slightly sharp (1.003x) sine layer for gentle chorus width
    function playInstrument(role, instr, freq, at, dur, vol, dest) {
        const ctx = ctxState.context;
        if (!ctx || !dest) return;
        if (role === "bass") {
            if (instr === "tape_bass" || instr === "acid_saw" || instr === "reese_bass") {
                const osc = ctx.createOscillator(), flt = ctx.createBiquadFilter(), g = ctx.createGain();
                osc.type = "triangle"; osc.frequency.setValueAtTime(freq, at);
                flt.type = "lowpass"; flt.Q.value = 1.1;
                flt.frequency.setValueAtTime(420, at);
                flt.frequency.exponentialRampToValueAtTime(140, at + dur);
                g.gain.setValueAtTime(0.0001, at);
                g.gain.linearRampToValueAtTime(vol * 0.88, at + 0.012);
                g.gain.exponentialRampToValueAtTime(0.001, at + dur * 1.15);
                osc.connect(flt); flt.connect(g); g.connect(dest);
                osc.start(at); osc.stop(at + dur * 1.18);
                tone(freq * 0.5, at, dur, vol * 0.32, "sine", dest, null, 0.012);
            } else if (instr === "mellow_sub") {
                tone(freq, at, dur * 1.15, vol * 0.92, "sine", dest, null, 0.014);
                tone(freq * 2, at, dur * 0.45, vol * 0.14, "triangle", dest, null, 0.010);
            } else if (instr === "fm_pluck") {
                tone(freq, at, dur * 0.85, vol * 0.86, "triangle", dest, freq * 0.99, 0.008);
                tone(freq * 2, at, 0.045, vol * 0.16, "sine", dest, freq, 0.004);
            } else if (instr === "upright_warm") {
                tone(freq, at, dur * 1.1, vol * 0.88, "triangle", dest, null, 0.012);
                tone(freq * 2, at, 0.055, vol * 0.12, "sine", dest, null, 0.006);
            } else if (instr === "warm_sub") {
                tone(freq, at, dur * 1.25, vol * 0.90, "sine", dest, null, 0.018);
                tone(freq * 0.5, at, dur * 1.1, vol * 0.25, "sine", dest, null, 0.020);
            } else {
                tone(freq, at, dur, vol, "sine", dest, null, 0.012);
            }
            return;
        }
        if (role === "keys") {
            if (instr === "felt_piano" || instr === "synth_clav") {
                const osc = ctx.createOscillator(), flt = ctx.createBiquadFilter(), g = ctx.createGain();
                osc.type = "triangle"; osc.frequency.setValueAtTime(freq, at);
                flt.type = "lowpass"; flt.frequency.value = Math.min(1150, freq * 2.1);
                g.gain.setValueAtTime(0.0001, at);
                g.gain.linearRampToValueAtTime(vol * 0.90, at + 0.014);
                g.gain.exponentialRampToValueAtTime(0.001, at + dur * 1.25);
                osc.connect(flt); flt.connect(g); g.connect(dest);
                osc.start(at); osc.stop(at + dur * 1.28);
                tone(freq * 0.5, at, 0.06, vol * 0.16, "sine", dest, null, 0.010);
            } else if (instr === "kalimba_ep" || instr === "chiptune_sq") {
                tone(freq, at, dur * 0.85, vol * 0.86, "sine", dest, null, 0.010);
                tone(freq * 3, at, 0.04, vol * 0.09, "triangle", dest, null, 0.005);
            } else if (instr === "pluck_harp") {
                tone(freq, at, dur * 1.05, vol * 0.84, "triangle", dest, null, 0.012);
                tone(freq * 2, at, 0.08, vol * 0.16, "sine", dest, null, 0.008);
            } else if (instr === "bell_fm") {
                tone(freq, at, dur * 1.4, vol * 0.78, "sine", dest, null, 0.014);
                tone(freq * 2, at, dur * 0.7, vol * 0.14, "sine", dest, null, 0.012);
            } else if (instr === "lofi_wurlitzer") {
                const osc = ctx.createOscillator(), flt = ctx.createBiquadFilter(), g = ctx.createGain();
                osc.type = "triangle"; osc.frequency.setValueAtTime(freq, at);
                flt.type = "lowpass"; flt.frequency.value = Math.min(950, freq * 1.8);
                g.gain.setValueAtTime(0.0001, at);
                g.gain.linearRampToValueAtTime(vol * 0.85, at + 0.016);
                g.gain.exponentialRampToValueAtTime(0.001, at + dur * 1.25);
                osc.connect(flt); flt.connect(g); g.connect(dest);
                osc.start(at); osc.stop(at + dur * 1.28);
                tone(freq, at, dur * 1.1, vol * 0.35, "sine", dest, null, 0.016);
            } else if (instr === "nylon_pluck") {
                const osc = ctx.createOscillator(), flt = ctx.createBiquadFilter(), g = ctx.createGain();
                osc.type = "triangle"; osc.frequency.setValueAtTime(freq, at);
                flt.type = "lowpass"; flt.frequency.setValueAtTime(Math.min(1100, freq * 2.2), at);
                flt.frequency.exponentialRampToValueAtTime(Math.max(220, freq * 1.1), at + dur);
                g.gain.setValueAtTime(0.0001, at);
                g.gain.linearRampToValueAtTime(vol * 0.82, at + 0.014);
                g.gain.exponentialRampToValueAtTime(0.001, at + dur * 1.15);
                osc.connect(flt); flt.connect(g); g.connect(dest);
                osc.start(at); osc.stop(at + dur * 1.18);
            } else {
                tone(freq, at, dur * 1.1, vol * 0.92, "triangle", dest, null, 0.012);
                tone(freq * 2, at, dur * 0.5, vol * 0.13, "sine", dest, null, 0.010);
            }
            return;
        }
        if (role === "melody") {
            if (instr === "flute_air") {
                tone(freq, at, dur * 1.2, vol * 0.82, "sine", dest, null, 0.018);
                noise(at, 0.06, vol * 0.055, dest, 2600);
            } else if (instr === "muted_horn" || instr === "brass_saw") {
                const osc = ctx.createOscillator(), flt = ctx.createBiquadFilter(), g = ctx.createGain();
                osc.type = "triangle"; osc.frequency.setValueAtTime(freq, at);
                flt.type = "lowpass"; flt.frequency.setValueAtTime(380, at);
                flt.frequency.exponentialRampToValueAtTime(980, at + dur * 0.45);
                g.gain.setValueAtTime(0.0001, at);
                g.gain.linearRampToValueAtTime(vol * 0.84, at + 0.018);
                g.gain.exponentialRampToValueAtTime(0.001, at + dur * 1.2);
                osc.connect(flt); flt.connect(g); g.connect(dest);
                osc.start(at); osc.stop(at + dur * 1.24);
            } else if (instr === "music_box" || instr === "chip_lead") {
                tone(freq, at, dur * 1.15, vol * 0.80, "sine", dest, null, 0.012);
                tone(freq * 2, at, dur * 0.38, vol * 0.11, "sine", dest, null, 0.010);
            } else if (instr === "marimba_bell") {
                tone(freq, at, dur * 0.88, vol * 0.88, "sine", dest, null, 0.009);
                tone(freq * 4, at, 0.03, vol * 0.09, "sine", dest, null, 0.004);
            } else if (instr === "warm_ocarina") {
                tone(freq, at, dur * 1.25, vol * 0.82, "sine", dest, null, 0.026);
                tone(freq * 0.5, at, dur * 1.1, vol * 0.18, "sine", dest, null, 0.026);
            } else if (instr === "silk_whistle") {
                const osc = ctx.createOscillator(), flt = ctx.createBiquadFilter(), g = ctx.createGain();
                osc.type = "sine"; osc.frequency.setValueAtTime(freq, at);
                flt.type = "lowpass"; flt.frequency.value = 1100;
                g.gain.setValueAtTime(0.0001, at);
                g.gain.linearRampToValueAtTime(vol * 0.78, at + 0.024);
                g.gain.exponentialRampToValueAtTime(0.001, at + dur * 1.25);
                osc.connect(flt); flt.connect(g); g.connect(dest);
                osc.start(at); osc.stop(at + dur * 1.28);
                noise(at, 0.045, vol * 0.025, dest, 2000);
            } else if (instr === "cello_hum") {
                const osc = ctx.createOscillator(), flt = ctx.createBiquadFilter(), g = ctx.createGain();
                osc.type = "triangle"; osc.frequency.setValueAtTime(freq * 0.5, at);
                flt.type = "lowpass"; flt.frequency.value = 750;
                g.gain.setValueAtTime(0.0001, at);
                g.gain.linearRampToValueAtTime(vol * 0.88, at + 0.028);
                g.gain.exponentialRampToValueAtTime(0.001, at + dur * 1.3);
                osc.connect(flt); flt.connect(g); g.connect(dest);
                osc.start(at); osc.stop(at + dur * 1.32);
                tone(freq, at, dur * 1.1, vol * 0.24, "sine", dest, null, 0.028);
            } else if (instr === "lofi_sine") {
                const osc = ctx.createOscillator(), flt = ctx.createBiquadFilter(), g = ctx.createGain();
                osc.type = "sine"; osc.frequency.setValueAtTime(freq, at);
                flt.type = "lowpass"; flt.frequency.value = 900;
                g.gain.setValueAtTime(0.0001, at);
                g.gain.linearRampToValueAtTime(vol * 0.80, at + 0.024);
                g.gain.exponentialRampToValueAtTime(0.001, at + dur * 1.2);
                osc.connect(flt); flt.connect(g); g.connect(dest);
                osc.start(at); osc.stop(at + dur * 1.24);
            } else {
                tone(freq, at, dur * 1.08, vol * 0.90, "triangle", dest, null, 0.015);
                tone(freq * 1.003, at, dur * 0.95, vol * 0.28, "sine", dest, null, 0.016);
            }
        }
    }

    // bare-bones oscillator note helper: includes a soft attack ramp (default ~12ms) so notes
    // don't click on onset, plus optional `endFrequency` for pitch-dropping kicks/bass plucks.
    function tone(frequency, at, duration, volume, type, destination, endFrequency, attackSec) {
        const context = ctxState.context;
        const oscillator = context.createOscillator();
        const gain = context.createGain();
        const atk = attackSec !== undefined ? attackSec : Math.min(0.014, duration * 0.22);
        oscillator.type = type;
        oscillator.frequency.setValueAtTime(frequency, at);
        if (endFrequency) oscillator.frequency.exponentialRampToValueAtTime(endFrequency, at + duration);
        gain.gain.setValueAtTime(0.0001, at);
        gain.gain.linearRampToValueAtTime(Math.max(0.0002, volume), at + Math.max(0.002, atk));
        gain.gain.exponentialRampToValueAtTime(0.0008, at + duration + 0.02);
        oscillator.connect(gain);
        gain.connect(destination);
        oscillator.start(at);
        oscillator.stop(at + duration + 0.03);
    }

    // generates a short burst of high-passed white noise (used for snares, hi-hats, and flute breath).
    function noise(at, duration, volume, destination, frequency) {
        const context = ctxState.context;
        const buffer = context.createBuffer(1, Math.max(1, Math.ceil(context.sampleRate * duration)), context.sampleRate);
        const data = buffer.getChannelData(0);
        for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
        const source = context.createBufferSource();
        const filter = context.createBiquadFilter();
        const gain = context.createGain();
        source.buffer = buffer;
        filter.type = "highpass";
        filter.frequency.value = frequency;
        gain.gain.setValueAtTime(volume, at);
        gain.gain.exponentialRampToValueAtTime(0.001, at + duration);
        source.connect(filter);
        filter.connect(gain);
        gain.connect(destination);
        source.start(at);
        source.stop(at + duration);
    }

    function desiredAutoMeter(activeVelocity, threshold) {
        if (activeView === "MEM. CARD") return "3/4";
        if (activeView === "NOTEPAD") return "6/8";
        if (activeView === "SETTINGS") return "5/4";
        if (activeView === "CREDITS") return "4/4";
        if (activeVelocity >= threshold) return "7/8";
        if (activeVelocity >= threshold * 0.45) return "5/4";
        return SHEETS[activeSheetIdx].meter || "4/4";
    }

    function pickArpNote(keys, step, mode) {
        if (!keys || !keys.length) return 440;
        const n = keys.length;
        if (mode === "down") return keys[(n - 1 - (step % n))];
        if (mode === "pingpong") {
            const cycle = Math.max(1, n * 2 - 2);
            const p = step % cycle;
            return keys[p < n ? p : cycle - p];
        }
        if (mode === "random") return keys[(step * 7 + barCount * 3) % n];
        return keys[step % n];
    }

    // core 16th-note step sequencer: runs on Web Audio's lookahead clock (`at`).
    // handles bar wrap-around, bar-quantized time signature changes, pad chord glides,
    // kick/snare/hat synthesis, arpeggiated keys (with extra sparkle if a comments modal is open), and melody.
    function playStep(at) {
        const sh = SHEETS[activeSheetIdx];
        let spec = METERS[activeMeter] || METERS["4/4"];
        if (stepInBar >= spec.steps) {
            stepInBar = 0;
            if (sh.subreddits && sh.subreddits.includes("random") && PROGRESSION.length > 1) {
                barCount = Math.floor(Math.random() * PROGRESSION.length);
            } else {
                barCount++;
            }
            // Quantize time-signature transitions cleanly to bar downbeat
            if (pendingMeter !== activeMeter) {
                activeMeter = pendingMeter;
                spec = METERS[activeMeter] || METERS["4/4"];
            }
        }
        const s = stepInBar;
        const chord = PROGRESSION[barCount % PROGRESSION.length];
        const isDownbeat = s === 0;
        const isAccent = spec.accent.includes(s);
        const drums = (sh.drums && sh.drums.kicks) ? sh.drums : spec;

        if (isDownbeat) {
            ctxState.padOscs.forEach((osc, i) => {
                osc.frequency.setTargetAtTime(chord.pad[i % chord.pad.length], at, 0.14);
            });
            $("chord-lbl").textContent = chord.name.toUpperCase() + " // " + activeMeter;
        }

        const inst = sh.instruments || {};
        if (layerOn.bass && (drums.kicks.includes(s) || (isAccent && s % 4 === 0))) {
            const bassFreq = isDownbeat ? chord.bass : (s % 8 === 6 ? chord.bass * 2 : chord.bass * 1.5);
            playInstrument("bass", inst.bass, bassFreq, at, 0.28, isDownbeat ? 0.44 : 0.28, ctxState.layers.bass);
        }

        if (layerOn.beat) {
            if (drums.kicks.includes(s)) {
                tone(isDownbeat ? 112 : 95, at, 0.16, isDownbeat ? 0.34 : 0.22, "sine", ctxState.layers.beat, 46, 0.003);
            }
            if (drums.snares.includes(s)) {
                noise(at, 0.10, 0.065, ctxState.layers.beat, 1750);
                tone(175, at, 0.05, 0.07, "triangle", ctxState.layers.beat, 110, 0.003);
            }
            if (drums.hats.includes(s)) {
                const vel = isAccent ? 0.032 : (s % 2 === 0 ? 0.018 : 0.010);
                noise(at, 0.03, vel, ctxState.layers.beat, 5200);
            }
        }

        const isWindowOpen = !!(window.parent && window.parent.document.querySelector("[data-testid='stDialog'], [role='dialog']"));
        if (layerOn.keys && (isDownbeat || isAccent || s % 2 === 0 || isWindowOpen)) {
            const note = pickArpNote(chord.keys, s + barCount, sh.arpMode);
            const dur = isDownbeat ? 0.32 : 0.16;
            playInstrument("keys", inst.keys, note, at, dur, isDownbeat ? 0.16 : 0.10, ctxState.layers.keys);
            if (isWindowOpen) tone(note * 2, at, dur * 0.5, 0.035, "sine", ctxState.layers.keys);
        }

        if (layerOn.melody && chord.melody && chord.melody.length) {
            const melFreq = chord.melody[s % chord.melody.length];
            if (melFreq) {
                playInstrument("melody", inst.melody, melFreq, at, 0.28, 0.15, ctxState.layers.melody);
            }
        }

        $("meter-lbl").textContent = activeMeter + " · " + (s + 1) + "/" + spec.steps;
        stepInBar++;
    }

    // plays tuned UI sound effects (save, upvote, downvote, dock, transmit, etc.)
    // pulled straight from the *active chord* so clicking buttons in the feed never clashes with the music.
    function playTunedInteraction(kind, label) {
        if (!$("interact-sfx").checked) return;
        interactCount++;
        $("state").textContent = "ACTION #" + interactCount + ": " + label;
        try {
            initializeAudio();
            const ctx = ctxState.context;
            if (!ctx) return;
            if (ctx.state === "suspended") ctx.resume().catch(() => {});
            if (ctx.state !== "running") {
                $("state").textContent = "PRESS START SESSION TO UNLOCK INTERACTION AUDIO";
                return;
            }
            const t = ctx.currentTime + 0.01;
            const out = ctxState.master;
            const chord = PROGRESSION[barCount % PROGRESSION.length];
            if (kind === "save") {
                tone(chord.keys[2], t, 0.18, 0.20, "triangle", out);
                tone(chord.keys[4], t + 0.07, 0.26, 0.22, "sine", out);
            } else if (kind === "unsave") {
                tone(chord.keys[3], t, 0.14, 0.15, "triangle", out);
                tone(chord.keys[0], t + 0.06, 0.20, 0.15, "sine", out);
            } else if (kind === "select") {
                tone(chord.keys[1], t, 0.14, 0.16, "triangle", out);
                tone(chord.keys[3], t + 0.06, 0.20, 0.14, "sine", out);
            } else if (kind === "load") {
                tone(chord.bass * 2, t, 0.24, 0.26, "sine", out, chord.bass);
                tone(chord.keys[0], t + 0.04, 0.30, 0.14, "triangle", out);
                tone(chord.keys[2], t + 0.08, 0.30, 0.12, "sine", out);
                noise(t, 0.14, 0.05, out, 2200);
            } else if (kind === "dock") {
                tone(chord.bass * 2, t, 0.28, 0.28, "triangle", out);
                tone(chord.keys[1], t + 0.06, 0.26, 0.22, "sine", out);
                tone(chord.keys[3 % chord.keys.length] * 2, t + 0.12, 0.36, 0.25, "sine", out);
                noise(t + 0.08, 0.10, 0.035, out, 3200);
                if (ctxState.padFilter && ctxState.context) {
                    ctxState.padFilter.frequency.setValueAtTime(1400, t);
                }
            } else if (kind === "undock") {
                tone(chord.keys[3 % chord.keys.length] * 2, t, 0.18, 0.20, "sine", out);
                tone(chord.keys[1], t + 0.06, 0.20, 0.16, "triangle", out);
                tone(chord.bass * 2, t + 0.12, 0.26, 0.22, "sine", out);
                if (ctxState.padFilter && ctxState.context) {
                    ctxState.padFilter.frequency.setValueAtTime(820, t);
                }
            } else if (kind === "upvote") {
                tone(chord.keys[0] * 2, t, 0.12, 0.24, "triangle", out);
                tone(chord.keys[2 % chord.keys.length] * 2, t + 0.04, 0.15, 0.26, "sine", out);
                tone(chord.keys[4 % chord.keys.length] * 2, t + 0.08, 0.24, 0.28, "sine", out);
                if (ctxState.padFilter && ctxState.context) {
                    const cur = ctxState.padFilter.frequency.value || 900;
                    ctxState.padFilter.frequency.setValueAtTime(Math.min(3800, cur + 600), t);
                    ctxState.padFilter.frequency.exponentialRampToValueAtTime(cur, t + 0.7);
                }
            } else if (kind === "downvote") {
                tone(chord.bass * 1.5, t, 0.20, 0.28, "triangle", out, chord.bass * 0.7);
                noise(t, 0.08, 0.04, out, 850);
            } else if (kind === "transmit") {
                for (let k = 0; k < 4; k++) {
                    const f = chord.keys[k % chord.keys.length] * 1.5;
                    tone(f, t + k * 0.045, 0.16, 0.22, "triangle", out);
                }
                tone(chord.bass, t + 0.18, 0.25, 0.36, "sine", out, chord.bass * 0.6);
                noise(t + 0.18, 0.12, 0.06, out, 4500);
            } else {
                const freq = chord.keys[interactCount % chord.keys.length];
                tone(freq, t, 0.13, 0.13, kind === "key" ? "sine" : "triangle", out);
            }
            if ($("scroll-link").checked && sensorAttached) {
                const nudge = kind === "transmit" ? 360 : kind === "dock" ? 280 : kind === "upvote" ? 220 : kind === "load" ? 320 : kind === "save" ? 210 : 120;
                scrollVelocity = Math.min(1600, scrollVelocity * 0.7 + nudge * 0.3);
                lastScrollAt = performance.now();
            }
        } catch (e) {}
    }

    function detectActiveView() {
        try {
            const checked = window.parent.document.querySelector(".st-key-menu input:checked");
            if (checked) {
                const lbl = checked.closest("label");
                const txt = (lbl ? lbl.innerText : "").trim().toUpperCase();
                if (txt && txt !== activeView) {
                    activeView = txt;
                    $("view-lbl").textContent = activeView;
                    selectSheetByView(txt);
                }
            }
        } catch (e) {}
    }

    function findScrollableElement() {
        try {
            const root = window.parent.document.querySelector(".st-key-feedscroll");
            if (!root) return null;
            if (root.scrollHeight > root.clientHeight + 4) return root;
            const nested = Array.from(root.querySelectorAll("div")).find(el => {
                const st = window.parent.getComputedStyle(el);
                return (st.overflowY === "auto" || st.overflowY === "scroll") && el.scrollHeight > el.clientHeight + 4;
            });
            return nested || root;
        } catch (error) {
            return null;
        }
    }

    function recordPace(amount) {
        if (!$("scroll-link") || !$("scroll-link").checked) return;
        const now = performance.now();
        const interval = Math.max(20, now - (lastInputAt || now - 80));
        const instant = Math.min(2400, Math.abs(amount) * 1000 / interval);
        scrollVelocity = scrollVelocity * 0.35 + instant * 0.65;
        lastInputAt = now;
        lastScrollAt = now;
    }

    // hooks into the parent Streamlit feed container to measure scroll velocity.
    // ignores sudden scrollHeight jumps (>24px) from lazy-loaded images/fallback SVGs ("SHIFTS FILTERED")
    // so DOM reflows don't randomly spike the BPM like the old Scroll Synth prototype did.
    function connectFeedSensor() {
        detectActiveView();
        if (feedEl && feedEl.isConnected) return true;
        try {
            const feed = findScrollableElement();
            if (!feed) {
                sensorAttached = false;
                return false;
            }
            feedEl = feed;
            lastScrollTop = feed.scrollTop;
            lastScrollHeight = feed.scrollHeight;

            feed.addEventListener("scroll", () => {
                const h = feed.scrollHeight;
                if (Math.abs(h - lastScrollHeight) > 24) {
                    lastScrollHeight = h;
                    lastScrollTop = feed.scrollTop;
                    shiftsFiltered++;
                    $("shifts-ignored").textContent = "SHIFTS FILTERED: " + shiftsFiltered;
                    return;
                }
                const dy = Math.abs(feed.scrollTop - lastScrollTop);
                lastScrollTop = feed.scrollTop;
                if (dy > 0) recordPace(dy);
            }, { passive: true });

            feed.addEventListener("wheel", event => recordPace(event.deltaY), { passive: true });
            let touchY = null;
            feed.addEventListener("touchstart", event => {
                touchY = event.touches.length ? event.touches[0].clientY : null;
            }, { passive: true });
            feed.addEventListener("touchmove", event => {
                if (touchY !== null && event.touches.length) {
                    const nextY = event.touches[0].clientY;
                    recordPace(touchY - nextY);
                    touchY = nextY;
                }
            }, { passive: true });

            sensorAttached = true;
            $("sensor").textContent = "FEED + SELECT* LINKED // BAR-SYNCED + SHIFT-GUARDED";
            return true;
        } catch (error) {
            sensorAttached = false;
            $("sensor").textContent = "FEED SENSOR BLOCKED // MANUAL TUNER ACTIVE";
            return false;
        }
    }

    // 40Hz main control loop (every 25ms):
    // 1) lerps Base Tempo toward newly selected sheets
    // 2) decays scroll velocity exponentially so tempo settles smoothly after you stop scrolling
    // 3) applies exponential BPM damping (`1 - exp(-dt / damping)`) so tempo glides instead of jittering
    // 4) schedules upcoming 16th-note steps within a 120ms Web Audio lookahead horizon (with swing)
    // 5) pushes live HUD telemetry to the bottom visualizer bar
    function refreshControls() {
        const threshold = Number($("threshold").value);
        const lift = Number($("lift").value);
        const damping = Number($("smoothing").value);
        const lerpDur = Number($("base-lerp-dur") ? $("base-lerp-dur").value : 1.8);
        const lerpMode = $("base-lerp-mode") ? $("base-lerp-mode").value : "smoothstep";
        const now = performance.now();

        if (Math.abs(baseLerpTarget - baseBpm) > 0.05) {
            const tLerp = Math.min(1, (now - baseLerpStartAt) / Math.max(50, lerpDur * 1000));
            baseBpm = baseLerpStart + (baseLerpTarget - baseLerpStart) * easeLerp(tLerp, lerpMode);
            $("manual").value = Math.round(baseBpm);
        } else {
            baseBpm = baseLerpTarget;
        }

        const scrollTempoOn = $("scroll-link").checked;
        const timeSinceInput = now - lastScrollAt;
        const rawVelocity = timeSinceInput < 1100
            ? scrollVelocity * Math.exp(-Math.max(0, timeSinceInput - 40) / 220)
            : 0;
        if (timeSinceInput >= 1100 || !scrollTempoOn) scrollVelocity = 0;
        const activeVelocity = scrollTempoOn ? rawVelocity : 0;
        const linkedTempo = scrollTempoOn && sensorAttached
            ? Math.min(lift, activeVelocity / threshold * lift)
            : 0;
        const target = baseBpm + linkedTempo;
        const delta = Math.min(0.2, Math.max(0.001, (now - lastTickAt) / 1000));
        lastTickAt = now;
        const blend = 1 - Math.exp(-delta / damping);
        smoothBpm += (target - smoothBpm) * blend;

        pendingMeter = sigSetting === "AUTO" ? desiredAutoMeter(activeVelocity, threshold) : sigSetting;
        if (!ctxState.running) activeMeter = pendingMeter;
        evaluateAdaptiveSheet(activeVelocity, threshold);

        $("bpm").textContent = String(Math.round(smoothBpm)).padStart(3, "0");
        $("target-bpm").textContent = String(Math.round(target)).padStart(3, "0");
        $("pace").textContent = activeVelocity < 80 ? "IDLE" : activeVelocity >= threshold ? "FAST" : "ACTIVE";
        const baseRounded = Math.round(baseBpm);
        $("manual-value").textContent = baseRounded !== Math.round(baseLerpTarget)
            ? (baseRounded + "→" + Math.round(baseLerpTarget))
            : String(baseRounded);
        if ($("base-lerp-value")) $("base-lerp-value").textContent = lerpDur.toFixed(1);
        $("threshold-value").textContent = String(threshold);
        $("lift-value").textContent = String(lift);
        $("smoothing-value").textContent = damping.toFixed(1);
        $("vol-value").textContent = String($("vol").value);
        const spec = METERS[activeMeter] || METERS["4/4"];
        $("meter-lbl").textContent = activeMeter + " · " + ((stepInBar % spec.steps) + 1) + "/" + spec.steps;
        $("meter-mode-lbl").textContent = sigSetting === "AUTO" ? ("AUTO -> " + pendingMeter) : ("LOCKED " + sigSetting);
        document.querySelectorAll("[data-sig]").forEach(btn => {
            btn.classList.toggle("auto-using", sigSetting === "AUTO" && btn.dataset.sig === activeMeter);
        });

        const normSmooth = Math.max(0, Math.min(100, (smoothBpm - 55) / (180 - 55) * 100));
        const normTarget = Math.max(0, Math.min(100, (target - 55) / (180 - 55) * 100));
        $("meter-smooth").style.width = normSmooth + "%";
        $("meter-target").style.left = "calc(" + normTarget + "% - 2px)";

        if (ctxState.running && ctxState.context && ctxState.context.state === "running") {
            const horizon = ctxState.context.currentTime + 0.12;
            const swing = SHEETS[activeSheetIdx].swing || 0;
            while (nextBeatAt < horizon) {
                playStep(nextBeatAt);
                const baseStep = 15 / smoothBpm; // 16th-note groove pulse
                const swingOffset = (stepInBar % 2 === 1 ? 1 : -1) * swing * baseStep;
                nextBeatAt += Math.max(0.04, baseStep + swingOffset);
            }
        }
        const total = elapsed + (ctxState.running ? (Date.now() - startedAt) : 0);
        const seconds = Math.floor(total / 1000);
        $("timer").textContent = String(Math.floor(seconds / 60)).padStart(2, "0") + ":" + String(seconds % 60).padStart(2, "0");

        const sh = SHEETS[activeSheetIdx];
        const lpf = Math.round(ctxState.padFilter ? ctxState.padFilter.frequency.value : (sh.cutoff || 820));
        const leftHud = "⚡ SONIC DECK // " + Math.round(smoothBpm) + " BPM · " + activeMeter + " · " + sh.title.toUpperCase() + " · LPF " + lpf + " Hz";
        const rightHud = "LIFT +" + Math.round(linkedTempo) + " BPM · " + $("pace").textContent + " · " + $("state").textContent.slice(0, 34);
        updateParentVisualizer(ctxState.running, leftHud, rightHud);
    }

    populateSheetSelect();
    selectSheet(0, null);
    if ($("sheet-select")) {
        $("sheet-select").addEventListener("change", e => {
            selectSheet(Number(e.target.value), "MANUAL PICK");
        });
    }
    if ($("next-sheet")) {
        $("next-sheet").addEventListener("click", () => {
            selectSheet((activeSheetIdx + 1) % SHEETS.length, "NEXT SHEET");
        });
    }

    $("manual").addEventListener("input", event => {
        baseBpm = Number(event.target.value);
        baseLerpStart = baseBpm;
        baseLerpTarget = baseBpm;
    });
    if ($("base-lerp-dur")) $("base-lerp-dur").addEventListener("input", refreshControls);
    if ($("base-lerp-mode")) $("base-lerp-mode").addEventListener("change", refreshControls);
    $("threshold").addEventListener("input", refreshControls);
    $("lift").addEventListener("input", refreshControls);
    $("smoothing").addEventListener("input", refreshControls);
    $("vol").addEventListener("input", event => {
        if (ctxState.master) ctxState.master.gain.value = (Number(event.target.value) / 100) * 0.28;
        refreshControls();
    });
    function syncReactivityUI() {
        const scrollOn = $("scroll-link").checked;
        const sfxOn = $("interact-sfx").checked;
        if ($("scroll-params")) $("scroll-params").classList.toggle("is-off", !scrollOn);
        if ($("react-mode-lbl")) {
            $("react-mode-lbl").textContent = (scrollOn ? "SCROLL ON" : "SCROLL OFF") + " · " + (sfxOn ? "SFX ON" : "SFX OFF");
        }
    }
    syncReactivityUI();
    $("scroll-link").addEventListener("change", () => {
        if (!$("scroll-link").checked) {
            scrollVelocity = 0;
            lastScrollAt = 0;
            lastInputAt = 0;
        }
        syncReactivityUI();
        if (!sensorAttached) $("sensor").textContent = "FEED SENSOR UNAVAILABLE // MANUAL TEMPO ACTIVE";
        refreshControls();
    });
    $("interact-sfx").addEventListener("change", syncReactivityUI);

    let tipTimer = null;
    function getDeckRect() {
        try {
            if (window.frameElement) return window.frameElement.getBoundingClientRect();
        } catch (e) {}
        return { left: 260, top: 140, width: 320, height: 880 };
    }

    // injects a floating cyber-drawer tooltip (`#formica-left-tip`) into the parent document
    // so hovering any Sonic Deck control slides out a hint without getting clipped by the iframe bounds.
    function ensureLeftTipBar() {
        try {
            const pDoc = window.parent.document;
            if (!pDoc || !pDoc.body) return null;
            let st = pDoc.getElementById("formica-left-tip-style");
            if (!st) {
                st = pDoc.createElement("style");
                st.id = "formica-left-tip-style";
                pDoc.head.appendChild(st);
            }
            st.textContent = [
                "#formica-left-tip{position:fixed;top:180px;z-index:96;pointer-events:none;width:8px;overflow:hidden;background:linear-gradient(225deg,rgba(19,23,34,.98),rgba(11,14,20,.99));border:2px solid #00f5ff;border-right:none;box-shadow:-4px 4px 0 #ff007f;clip-path:polygon(14px 0,100% 0,100% 100%,0 100%,0 14px);opacity:.78;transition:width .24s cubic-bezier(.22,1,.36,1),top .16s ease-out,opacity .18s ease;font-family:'Space Mono','Courier New',monospace;}",
                "#formica-left-tip.open{opacity:1;}",
                "#formica-left-tip.right{border-left:none;border-right:2px solid #00f5ff;box-shadow:4px 4px 0 #ff007f;background:linear-gradient(135deg,rgba(19,23,34,.98),rgba(11,14,20,.99));clip-path:polygon(0 0,calc(100% - 14px) 0,100% 14px,100% 100%,0 100%);}",
                "#formica-left-tip.narrow{opacity:0;border-right:2px solid #00f5ff;}",
                "#formica-left-tip.narrow.open{opacity:1;}",
                "#formica-left-tip .ftip-tray{display:flex;align-items:stretch;width:234px;}",
                "#formica-left-tip .ftip-spine{width:8px;flex:none;background:repeating-linear-gradient(135deg,#00f5ff 0 5px,#0b0e14 5px 10px);border-right:1px solid #2e364f;}",
                "#formica-left-tip.open .ftip-spine{background:repeating-linear-gradient(135deg,#ffe600 0 5px,#0b0e14 5px 10px);}",
                "#formica-left-tip .ftip-eq{width:22px;flex:none;background:#0b0e14;border-right:1px solid #2e364f;display:flex;flex-direction:column;justify-content:center;gap:3px;padding:6px 4px;}",
                "#formica-left-tip .ftip-eq i{display:block;height:4px;border-radius:1px;background:#00f5ff;width:45%;margin-left:auto;transition:width .2s;}",
                "#formica-left-tip.open .ftip-eq i{animation:ftipEq .65s ease-in-out infinite alternate;}",
                "#formica-left-tip .ftip-eq i:nth-child(2){background:#ffe600;animation-delay:.12s;width:85%;}",
                "#formica-left-tip .ftip-eq i:nth-child(3){background:#ff007f;animation-delay:.25s;width:65%;}",
                "#formica-left-tip .ftip-eq i:nth-child(4){background:#ffe600;animation-delay:.38s;width:95%;}",
                "#formica-left-tip .ftip-eq i:nth-child(5){background:#00f5ff;animation-delay:.5s;width:55%;}",
                "@keyframes ftipEq{0%{width:25%;}100%{width:100%;}}",
                "#formica-left-tip .ftip-body{flex:1;min-width:0;padding:8px 10px 9px 10px;}",
                "#formica-left-tip .ftip-head{display:flex;justify-content:space-between;align-items:center;gap:6px;margin-bottom:4px;border-bottom:1px dashed #2e364f;padding-bottom:3px;}",
                "#formica-left-tip .ftip-title{font-size:9px;font-weight:700;letter-spacing:.12em;color:#ffe600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}",
                "#formica-left-tip .ftip-tag{font-size:8px;font-weight:700;letter-spacing:.12em;color:#ff007f;}",
                "#formica-left-tip .ftip-text{font-size:10px;line-height:1.45;color:#eef2fa;}",
                "#formica-left-tip .ftip-bar{height:3px;margin-top:6px;background:linear-gradient(270deg,#00f5ff,#ffe600,#ff007f);}"
            ].join("");

            let bar = pDoc.getElementById("formica-left-tip");
            if (!bar) {
                bar = pDoc.createElement("div");
                bar.id = "formica-left-tip";
                bar.innerHTML =
                    '<div class="ftip-tray">' +
                    '<div class="ftip-spine"></div>' +
                    '<div class="ftip-eq"><i></i><i></i><i></i><i></i><i></i></div>' +
                    '<div class="ftip-body">' +
                    '<div class="ftip-head"><span class="ftip-title" id="ftip-title">DECK HINT</span><span class="ftip-tag">&#9835; BAR</span></div>' +
                    '<div class="ftip-text" id="ftip-text">Hover any Sonic Deck setting.</div>' +
                    '<div class="ftip-bar"></div>' +
                    '</div></div>';
                pDoc.body.appendChild(bar);
            }
            positionLeftTipBar(bar, null, false);
            return bar;
        } catch (e) {
            return null;
        }
    }

    // anchors the tooltip drawer to the left edge of the deck if >=165px fits,
    // flips it to the right edge if the left side is too cramped, or overlays inside if super narrow.
    function positionLeftTipBar(bar, el, isOpen) {
        if (!bar) return;
        const rect = getDeckRect();
        const winW = window.parent.innerWidth || 1280;
        const rightSpace = winW - rect.right;
        const fitsLeft = rect.left >= 165;
        const fitsRight = !fitsLeft && rightSpace >= 165;
        const targetW = fitsLeft
            ? Math.min(234, Math.floor(rect.left - 8))
            : (fitsRight ? Math.min(234, Math.floor(rightSpace - 8)) : 226);
        bar.classList.toggle("right", fitsRight);
        bar.classList.toggle("narrow", !fitsLeft && !fitsRight);
        if (fitsLeft) {
            bar.style.left = "auto";
            bar.style.right = Math.round(winW - rect.left) + "px";
            bar.style.width = (isOpen ? targetW : 8) + "px";
        } else if (fitsRight) {
            bar.style.right = "auto";
            bar.style.left = Math.round(rect.right) + "px";
            bar.style.width = (isOpen ? targetW : 8) + "px";
        } else {
            bar.style.right = "auto";
            bar.style.left = "8px";
            bar.style.width = (isOpen ? targetW : 0) + "px";
        }
        const tray = bar.querySelector(".ftip-tray");
        if (tray) tray.style.width = targetW + "px";

        const rawTop = el
            ? (rect.top + el.getBoundingClientRect().top + (el.getBoundingClientRect().height / 2) - 36)
            : (rect.top + 120);
        const maxTop = Math.max(80, (window.parent.innerHeight || 800) - 115);
        bar.style.top = Math.round(Math.max(70, Math.min(maxTop, rawTop))) + "px";
    }

    function showLeftTip(el) {
        const bar = ensureLeftTipBar();
        if (!bar) return;
        clearTimeout(tipTimer);
        try {
            const pDoc = window.parent.document;
            const titleEl = pDoc.getElementById("ftip-title");
            const textEl = pDoc.getElementById("ftip-text");
            if (titleEl) titleEl.textContent = "♪ " + (el.dataset.label || "TUNER TIP");
            if (textEl) textEl.textContent = el.dataset.hint || "";
            positionLeftTipBar(bar, el, true);
            bar.classList.add("open");
        } catch (e) {}
    }

    function hideLeftTip() {
        clearTimeout(tipTimer);
        tipTimer = setTimeout(() => {
            try {
                const bar = window.parent.document.getElementById("formica-left-tip");
                if (bar) {
                    bar.classList.remove("open");
                    positionLeftTipBar(bar, null, false);
                }
            } catch (e) {}
        }, 90);
    }

    ensureLeftTipBar();
    function syncDeckHeight() {
        try {
            const frame = window.frameElement;
            if (!frame) return;
            const deck = document.querySelector(".deck");
            const h = deck ? Math.ceil(deck.getBoundingClientRect().height) + 8 : document.documentElement.scrollHeight;
            if (h > 100) {
                frame.style.height = h + "px";
                frame.setAttribute("height", String(h));
                let p = frame.parentElement;
                for (let i = 0; i < 3 && p; i++) {
                    if (p.style && p.style.height && p.style.height !== "auto") {
                        p.style.height = h + "px";
                    }
                    p = p.parentElement;
                }
            }
        } catch (e) {}
    }
    syncDeckHeight();
    if (typeof ResizeObserver !== "undefined") {
        const deckEl = document.querySelector(".deck");
        if (deckEl) new ResizeObserver(syncDeckHeight).observe(deckEl);
    }
    window.addEventListener("resize", syncDeckHeight);
    document.querySelectorAll("[data-hint]").forEach(el => {
        el.addEventListener("mouseenter", () => showLeftTip(el));
        el.addEventListener("mouseleave", hideLeftTip);
        el.addEventListener("focusin", () => showLeftTip(el));
        el.addEventListener("focusout", hideLeftTip);
    });

    document.querySelectorAll("[data-sig]").forEach(button => {
        button.addEventListener("click", () => {
            sigSetting = button.dataset.sig;
            document.querySelectorAll("[data-sig]").forEach(b => {
                b.setAttribute("aria-pressed", String(b === button));
                b.classList.toggle("auto-using", sigSetting === "AUTO" && b.dataset.sig === activeMeter);
            });
            $("state").textContent = sigSetting === "AUTO" ? "METER: AUTO BY APP USAGE" : "METER LOCKED TO " + sigSetting + " (NEXT BAR)";
        });
    });

    function setLayerVolumeFromClientX(button, clientX) {
        const name = button.dataset.layer;
        const rect = button.getBoundingClientRect();
        const frac = Math.max(0, Math.min(1, (clientX - rect.left) / Math.max(1, rect.width)));
        const pct = Math.round(frac * 100);
        layerVol[name] = pct;
        if (pct > 0 && !layerOn[name]) layerOn[name] = true;
        syncLayerButtonUI(name);
        setLayerGain(name, computeLayerGain(name));
        $("state").textContent = name.toUpperCase() + " VOLUME: " + pct + "%";
    }

    document.querySelectorAll("[data-layer]").forEach(button => {
        const name = button.dataset.layer;
        const hit = button.querySelector(".lvol-hit");
        let draggingVol = false;
        let suppressClick = false;

        if (hit) {
            hit.addEventListener("pointerdown", event => {
                event.preventDefault();
                event.stopPropagation();
                draggingVol = true;
                suppressClick = true;
                button.classList.add("vol-active");
                setLayerVolumeFromClientX(button, event.clientX);
            });
            window.addEventListener("pointermove", event => {
                if (!draggingVol) return;
                setLayerVolumeFromClientX(button, event.clientX);
            });
            window.addEventListener("pointerup", () => {
                if (!draggingVol) return;
                draggingVol = false;
                button.classList.remove("vol-active");
                setTimeout(() => { suppressClick = false; }, 0);
            });
        }

        button.addEventListener("wheel", event => {
            event.preventDefault();
            const delta = event.deltaY < 0 ? 5 : -5;
            const nextPct = Math.max(0, Math.min(100, (layerVol[name] ?? 100) + delta));
            layerVol[name] = nextPct;
            if (nextPct > 0 && !layerOn[name]) layerOn[name] = true;
            syncLayerButtonUI(name);
            setLayerGain(name, computeLayerGain(name));
            $("state").textContent = name.toUpperCase() + " VOLUME: " + nextPct + "%";
        }, { passive: false });

        button.addEventListener("click", () => {
            if (suppressClick) return;
            layerOn[name] = !layerOn[name];
            syncLayerButtonUI(name);
            setLayerGain(name, computeLayerGain(name));
        });
    });

    $("power").addEventListener("click", async () => {
        initializeAudio();
        if (!ctxState.context) return;
        if (ctxState.running) {
            elapsed += Date.now() - startedAt;
            ctxState.running = false;
            await ctxState.context.suspend();
            $("power").innerHTML = "&#9654; RESUME SESSION";
            $("state").textContent = "PAUSED // YOUR TEMPO, YOUR CALL";
        } else {
            await ctxState.context.resume();
            ctxState.running = true;
            startedAt = Date.now();
            nextBeatAt = ctxState.context.currentTime + 0.05;
            $("power").innerHTML = "&#10074;&#10074; PAUSE SESSION";
            $("state").textContent = "SESSION LIVE // TUNE METER & LAYERS";
        }
    });

    $("reset").addEventListener("click", async () => {
        if (ctxState.context) await ctxState.context.suspend();
        elapsed = 0;
        ctxState.running = false;
        scrollVelocity = 0;
        lastScrollAt = 0;
        intermissionUntil = 0;
        intermissionPendingReturn = false;
        lastSpoolActive = false;
        readingFocusUntil = 0;
        shiftsFiltered = 0;
        interactCount = 0;
        lastDetectedAtm = null;
        stepInBar = 0;
        barCount = 0;

        // Reset Master Volume
        $("vol").value = "70";
        if (ctxState.master) ctxState.master.gain.value = 0.70 * 0.28;

        // Reset Music & Meter
        if ($("auto-sample")) $("auto-sample").checked = true;
        sigSetting = "AUTO";
        document.querySelectorAll("[data-sig]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.sig === "AUTO")));

        // Reset all 5 synth layers ON before loading default sheet volumes
        ["pad", "bass", "beat", "keys", "melody"].forEach(name => {
            layerOn[name] = true;
        });

        // Reset Tempo & Smoothing
        if ($("base-lerp-dur")) $("base-lerp-dur").value = "1.8";
        if ($("base-lerp-mode")) $("base-lerp-mode").value = "smoothstep";
        $("smoothing").value = "0.6";

        // Reset Feed Reactivity
        $("scroll-link").checked = true;
        $("interact-sfx").checked = true;
        $("threshold").value = "380";
        $("lift").value = "28";
        syncReactivityUI();

        // Reload initial sheet (also resets baseBpm, manual slider, pad: 50%, others: 100%)
        selectSheet(0, null);
        smoothBpm = baseBpm;
        activeMeter = SHEETS[0].meter || "4/4";
        pendingMeter = activeMeter;

        $("shifts-ignored").textContent = "SHIFTS FILTERED: 0";
        $("power").innerHTML = "&#9654; START SESSION";
        $("state").textContent = "DECK & SETTINGS RESET // READY";
        refreshControls();
    });

    // peeks at the currently open post's subreddit badge and either loads a matching YAML sheet
    // or shifts base BPM + pad filter cutoff to match the subreddit's vibe (ambient vs cyber vs analog).
    let lastDetectedAtm = null;
    function checkSubredditAtmosphere() {
        try {
            const sideEl = window.parent.document.querySelector(".side-post-header[data-subreddit]");
            if (sideEl) {
                const sub = (sideEl.getAttribute("data-subreddit") || "").toLowerCase();
                if (sub && sub !== lastDetectedAtm) {
                    lastDetectedAtm = sub;
                    if ($("auto-sample") && $("auto-sample").checked) {
                        const indexed = SHEETS.map((sh, i) => ({ sh, i }));
                        const exact = indexed.filter(x => x.sh.subreddits.includes(sub));
                        const wildcards = indexed.filter(x =>
                            x.sh.subreddits.includes("all") ||
                            x.sh.subreddits.includes("*") ||
                            x.sh.subreddits.includes("random")
                        );
                        const matches = exact.length ? exact.concat(wildcards) : wildcards;
                        if (matches.length) {
                            const pool = matches.length > 1 ? matches.filter(x => x.i !== activeSheetIdx) : matches;
                            const chosen = pool[Math.floor(Math.random() * pool.length)];
                            const tag = chosen.sh.subreddits.includes("random")
                                ? ("RANDOM r/" + sub.toUpperCase())
                                : (chosen.sh.subreddits.includes("all") || chosen.sh.subreddits.includes("*"))
                                    ? ("ALL-SUBS r/" + sub.toUpperCase())
                                    : ("SYNC r/" + sub.toUpperCase());
                            selectSheet(chosen.i, tag);
                            return;
                        }
                    }
                    if (["ambientmusic", "slowliving", "slowweb", "typography", "fieldrecording", "audiophile"].includes(sub)) {
                        baseBpm = 68;
                        if (ctxState.padFilter && ctxState.context) {
                            ctxState.padFilter.frequency.setTargetAtTime(520, ctxState.context.currentTime, 0.25);
                        }
                        $("state").textContent = "ATMOSPHERE: r/" + sub.toUpperCase() + " // AMBIENT FOCUS [68 BPM]";
                    } else if (["jungle", "futurebeats", "chiptunes", "cyberdeck", "glitch_art"].includes(sub)) {
                        baseBpm = 142;
                        if (ctxState.padFilter && ctxState.context) {
                            ctxState.padFilter.frequency.setTargetAtTime(2600, ctxState.context.currentTime, 0.25);
                        }
                        $("state").textContent = "ATMOSPHERE: r/" + sub.toUpperCase() + " // BREAKBEAT CYBER [142 BPM]";
                    } else {
                        baseBpm = 88;
                        if (ctxState.padFilter && ctxState.context) {
                            ctxState.padFilter.frequency.setTargetAtTime(1100, ctxState.context.currentTime, 0.25);
                        }
                        $("state").textContent = "ATMOSPHERE: r/" + sub.toUpperCase() + " // ANALOG SATURATION [88 BPM]";
                    }
                    $("manual").value = Math.round(baseBpm);
                }
            } else if (lastDetectedAtm) {
                lastDetectedAtm = null;
                const sh = SHEETS[activeSheetIdx];
                baseBpm = sh.bpm || 96;
                $("manual").value = Math.round(baseBpm);
                if (ctxState.padFilter && ctxState.context) {
                    ctxState.padFilter.frequency.setTargetAtTime(sh.cutoff || 820, ctxState.context.currentTime, 0.25);
                }
                $("state").textContent = "SHEET: " + sh.title.toUpperCase() + " [" + Math.round(baseBpm) + " BPM]";
            }
        } catch (e) {}
    }

    let sideSensorAttached = false;
    function connectSideScrollSensor() {
        try {
            const side = window.parent.document.querySelector("[data-testid='stDialog'], [role='dialog'], .st-key-sidescroll");
            if (!side) {
                sideSensorAttached = false;
                return;
            }
            if (sideSensorAttached && side.isConnected) return;
            sideSensorAttached = true;
            let lastSideTop = side.scrollTop;
            
            side.addEventListener("scroll", () => {
                const dy = Math.abs(side.scrollTop - lastSideTop);
                lastSideTop = side.scrollTop;
                if (dy > 0) {
                    recordPace(dy * 1.5);
                    if (ctxState.context && ctxState.padFilter) {
                        const maxScroll = Math.max(1, side.scrollHeight - side.clientHeight);
                        const frac = Math.min(1, side.scrollTop / maxScroll);
                        const sweep = 550 + frac * 2200;
                        ctxState.padFilter.frequency.setTargetAtTime(sweep, ctxState.context.currentTime, 0.08);
                    }
                }
            }, { passive: true });
            
            side.addEventListener("wheel", e => recordPace(e.deltaY * 1.5), { passive: true });
        } catch (e) {}
    }

    function checkSpoolingIntermission() {
        try {
            const spoolGo = !!(window.parent && window.parent.document.querySelector(".spool.go"));
            const now = performance.now();
            if (spoolGo) {
                intermissionUntil = Math.max(intermissionUntil, now + 2500);
                intermissionPendingReturn = true;
                if (!lastSpoolActive) {
                    const cur = SHEETS[activeSheetIdx];
                    if (!cur || (cur.mood !== "LOADING" && cur.mood !== "INTERMISSION")) {
                        triggerIntermissionSheet("NEXT SIDE SPOOLING");
                    }
                }
            } else if (lastSpoolActive) {
                // Spooling just finished and new posts are now rendered
                resumeFeedAfterIntermission("NEW POSTS LOADED");
            } else if (intermissionPendingReturn && now >= intermissionUntil) {
                // Fallback if click triggered intermission without catching .spool.go
                resumeFeedAfterIntermission("NEW POSTS LOADED");
            }
            lastSpoolActive = spoolGo;
        } catch (e) {}
    }

    const timerHost = (() => { try { return window.parent || window; } catch (e) { return window; } })();
    const sensorTimerId = timerHost.setInterval(() => {
        if (!connectFeedSensor() && !sensorAttached) {
            $("sensor").textContent = activeView + " VIEW // SELECT* & MANUAL TUNER ACTIVE";
        }
        connectSideScrollSensor();
        checkSubredditAtmosphere();
        checkSpoolingIntermission();
    }, 150);
    const controlTimerId = timerHost.setInterval(refreshControls, 25);

    try {
        const pDoc = window.parent.document;
        const onParentPointerDown = e => {
            const target = e.target;
            if (!target || !target.closest) return;

            const inMenu = target.closest(".st-key-menu");
            if (inMenu) {
                const lbl = target.closest("label");
                const txt = (lbl ? (lbl.innerText || lbl.textContent) : "").trim().toUpperCase();
                if (txt) {
                    activeView = txt;
                    $("view-lbl").textContent = activeView;
                    selectSheetByView(txt);
                    playTunedInteraction("select", "SELECT* -> " + txt);
                }
                return;
            }

            if (!target.closest(".st-key-feedscroll, .st-key-sidescroll, .st-key-stage, [data-testid='stDialog'], [role='dialog']")) return;

            const btn = target.closest("button");
            if (btn) {
                const txt = (btn.innerText || btn.textContent || "").trim().toUpperCase();
                if (txt.includes("SAVE TO MEM")) {
                    playTunedInteraction("save", "SAVE TO MEM.");
                } else if (txt.includes("SAVED")) {
                    playTunedInteraction("unsave", "REMOVED FROM MEM.");
                } else if (txt.includes("LOAD NEXT SIDE") || txt.includes("GENERATE MORE")) {
                    triggerIntermissionSheet(txt.includes("GENERATE") ? "LOREM TAPE INTERMISSION" : "NEXT SIDE INTERMISSION");
                    playTunedInteraction("load", txt.includes("GENERATE") ? "LOREM TAPE GEN" : "LOAD NEXT SIDE");
                } else if (txt.includes("COMMENTS WINDOW") || txt.includes("SIDE COMMENTS") || txt.includes("OPEN TO SIDE")) {
                    readingFocusUntil = performance.now() + 9000;
                    playTunedInteraction("dock", "OPEN COMMENTS WINDOW");
                } else if (txt.includes("CLOSE DOCK") || txt.includes("CLOSE")) {
                    playTunedInteraction("undock", "CLOSE WINDOW");
                } else if (txt.includes("▲") || txt.includes("+1") || txt.includes("UPVOTE")) {
                    playTunedInteraction("upvote", "COMMENT ▲ UPVOTE (+1)");
                } else if (txt.includes("▼") || txt.includes("-1") || txt.includes("DOWNVOTE")) {
                    playTunedInteraction("downvote", "COMMENT ▼ DOWNVOTE (-1)");
                } else if (txt.includes("BROADCAST") || txt.includes("TRANSMIT")) {
                    playTunedInteraction("transmit", "SIGNAL BROADCAST");
                } else {
                    playTunedInteraction("btn", txt.slice(0, 16) || "BUTTON PRESS");
                }
                return;
            }
            if (target.closest(".side-comment-card, .comment-card, .comments-toggle")) {
                readingFocusUntil = performance.now() + 8000;
                playTunedInteraction("select", "COMMENT FREQUENCY TOUCH");
                return;
            }
            if (target.closest(".card")) {
                readingFocusUntil = performance.now() + 7000;
                playTunedInteraction("card", "CARD CLICK");
            } else {
                playTunedInteraction("click", "STAGE INTERACTION");
            }
        };

        const onParentKeyDown = e => {
            const target = e.target;
            if (!target || !target.closest) return;
            if (!target.closest(".st-key-menu, .st-key-feedscroll, .st-key-stage")) return;
            const now = performance.now();
            if (now - lastKeyAt < 75) return;
            lastKeyAt = now;
            playTunedInteraction("key", "KEY " + e.key.toUpperCase());
        };

        const onParentResize = () => {
            const bar = pDoc.getElementById("formica-left-tip");
            if (bar) positionLeftTipBar(bar, null, bar.classList.contains("open"));
            syncDeckHeight();
        };

        pDoc.addEventListener("pointerdown", onParentPointerDown, { capture: true, passive: true });
        pDoc.addEventListener("keydown", onParentKeyDown, { capture: true, passive: true });
        window.parent.addEventListener("resize", onParentResize, { passive: true });
        window.addEventListener("pagehide", () => {
            pDoc.removeEventListener("pointerdown", onParentPointerDown, { capture: true });
            pDoc.removeEventListener("keydown", onParentKeyDown, { capture: true });
            window.parent.removeEventListener("resize", onParentResize);
            const leftTip = pDoc.getElementById("formica-left-tip");
            if (leftTip) leftTip.remove();
            timerHost.clearInterval(sensorTimerId);
            timerHost.clearInterval(controlTimerId);
            stopParentVisualizer();
            if (ctxState.context && ctxState.context.state !== "closed") ctxState.context.close().catch(() => {});
        });
    } catch (e) {}
})();
</script>
</body>
</html>
"""


def sonic_deck_html(sheets=None):
    import json
    from sheets import load_sheets
    from visualizer import VIZ_BRIDGE_JS
    data = sheets if sheets is not None else load_sheets()
    payload = json.dumps(data).replace("</", "<\\/")
    return SONIC_DECK_HTML.replace("__SHEETS_DATA__", payload).replace("__VIZ_BRIDGE__", VIZ_BRIDGE_JS)
