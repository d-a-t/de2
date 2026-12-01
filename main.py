"""Formicapunk OS — main Streamlit application."""
import copy
import html
import os
import time
import yaml
import streamlit as st
import streamlit.components.v1 as components

from data import (
    REDDIT_CACHE_FILE,
    SAMPLE,
    art,
    clear_reddit_cache,
    generate_lorem_posts,
    get_posts,
    load_reddit_cache,
    save_reddit_cache,
)
from local_player import player_html
from music import MUSIC_DIR, clear_cover_cache, load_library
from reddit_bridge import (
    build_console_snippet,
    build_userscript,
    clear_browser_posts,
    export_example_posts,
    load_browser_posts,
    save_browser_posts,
    start_reddit_bridge,
)
from scroll_proto_player import scroll_proto_html
from sheets import (
    CHORD_PRESETS,
    DRUM_PRESETS,
    SHEETS_DIR,
    format_melody_line,
    generate_lofi_melody,
    load_sheets,
    parse_melody_line,
    save_sheet,
    sheet_to_yaml,
)
from sonic_deck import sonic_deck_html
from spotify import has_keys
from styles import APP_CSS

st.set_page_config(page_title="Formicapunk OS", page_icon="✦", layout="wide")

tracks = load_library()
sheets = load_sheets()
S = st.session_state
_env_dev = os.environ.get("FORMICAPUNK_DEV", "").lower() in ("1", "true", "yes") or st.query_params.get("dev") == "1"
S.setdefault("_dev_mode", _env_dev)
if "dev_mode" in S:
    S["_dev_mode"] = bool(S["dev_mode"])
DEV_MODE = bool(S["_dev_mode"])
bridge_port = start_reddit_bridge() if DEV_MODE else 8766
S.setdefault("block", 1)
S.setdefault("saved", [])
S.setdefault("per", 30)
S.setdefault("spooling", False)
S.setdefault("player_mode", "CASSETTE DECK")
S.setdefault("force_svg_fallback", False)

if "posts" not in S:
    S.posts, S.live = get_posts()

posts, live = S.posts, S.live
SRC = {"API": "REDDIT API", "RSS": "REDDIT RSS", "JSON": "REDDIT JSON", "BROWSER": "LIVE BROWSER"}.get(posts[0].get("src", ""), "REDDIT") if live else ""
svg_count = sum(1 for p in posts if S.force_svg_fallback or not p.get("image"))

st.markdown(APP_CSS, unsafe_allow_html=True)

_AMBIENT_SUBS = {"ambientmusic", "slowliving", "slowweb", "typography", "fieldrecording", "audiophile"}
_CYBER_SUBS = {"jungle", "futurebeats", "chiptunes", "cyberdeck", "glitch_art"}

_DEFAULT_BARS_YAML = """- name: Bbmaj9
  bass: Bb1
  pad: [Bb2, D3, F3, A3, C4]
  keys: [F4, A4, Bb4, C5, D5]
  melody: [D5, null, C5, A4, null, F4, null, G4, A4, null, C5, null, D5, null, F5, null]
- name: Gm9
  bass: G1
  pad: [G2, Bb2, D3, F3, A3]
  keys: [D4, F4, G4, A4, Bb4]
  melody: [Bb4, null, A4, G4, null, D4, null, F4, G4, null, A4, null, Bb4, null, D5, null]
"""


def subreddit_atmosphere(sub):
    """Return (label, css_color, description) for a post's subreddit."""
    s = (sub or "").lower()
    if s in _AMBIENT_SUBS:
        return "AMBIENT CALM", "var(--cyan)", "WARM LOW-PASS FILTER // 68 BPM"
    if s in _CYBER_SUBS:
        return "BREAKBEAT CYBER", "var(--magenta)", "SYNCOPATED 16THS // 142 BPM"
    return "ANALOG TAPE", "var(--yellow)", "FLUTTER & CAPSTAN WOW // 88 BPM"


def render_comment_card(c):
    """Render a single comment box with author, karma score pill, timestamp, and body."""
    e = html.escape
    score = c.get("score", 0)
    cls = "high" if score >= 400 else ("neg" if score < 0 else "pos")
    return (
        f'<div class="cmt-card">'
        f'<div class="cmt-head">'
        f'<span class="cmt-user">u/{e(c.get("author", "anonymous"))}</span>'
        f'<div><span class="cmt-pts {cls}">▲ {score:+d} PTS</span>'
        f'<span class="cmt-time">· {e(c.get("time", "recent"))}</span></div>'
        f'</div>'
        f'<p class="cmt-msg">{e(c.get("body", ""))}</p>'
        f'</div>'
    )


def loading_spool_animation(active=False):
    g = "".join(
        f'<g class="reel"><circle cx="{x}" cy="22" r="16" fill="#e9e6f5"/>'
        f'<path d="M{x} 8v28M{x-14} 22h28M{x-10} 12l20 20M{x+10} 12l-20 20" stroke="#0c0c10" stroke-width="2.5"/></g>'
        for x in (45, 125)
    )
    return (
        f'<div class="spool{" go" if active else ""}"><div class="strip"><div class="tape-line"></div>'
        f'<div class="full-cassette"><div class="cass-lab"><span>SIDE B</span><span>LOADING</span></div>'
        f'<div class="cass-stripe"></div><div class="cass-win">'
        f'<svg viewBox="0 0 170 44" width="100%" role="img" aria-label="Full cassette rolling reels">'
        f'<rect width="170" height="44" rx="20" fill="#0c0c10"/>{g}'
        f'<path d="M65 22h40" stroke="#8b88a8" stroke-width="2.5" stroke-dasharray="2 3"/></svg></div></div></div></div>'
    )


def card(p, i, n):
    e = html.escape
    use_img = bool(p.get("image")) and not S.force_svg_fallback
    tag = "REDDIT IMG" if use_img else "GENERATED ART"
    img = f'<img alt="" referrerpolicy="no-referrer" loading="lazy" onerror="this.style.display=\'none\'" src="{e(p["image"])}">' if use_img else ""
    sc = "—" if p.get("score") is None else p["score"]
    comments = p.get("comments", [])
    cm = len(comments) if comments else (p.get("num_comments") or 0)
    top_score = max((c.get("score", 0) for c in comments), default=0) if comments else 0
    top_badge = f'<span class="cmt-badge">▲ TOP +{top_score}</span>' if comments else ""
    rendered = "".join(render_comment_card(c) for c in comments) or '<div class="cmt-card"><p class="cmt-msg">No transmission chatter on this frequency.</p></div>'

    drawer = (
        f'<details class="comments-drawer">'
        f'<summary class="comments-toggle">'
        f'<div class="cmt-toggle-left"><span>💬</span><span>COMMENTS // TRANSMISSIONS ({cm})</span></div>'
        f'<div class="cmt-toggle-right">{top_badge}<span class="cmt-action">PREVIEW IN-CARD ▾</span></div>'
        f'</summary>'
        f'<div class="comments-body">'
        f'<div class="comments-bar"><span>// ARCHIVED SIGNALS ({cm})</span><span>CLICK [COMMENTS WINDOW 💬] FOR FULL INTERACTION</span></div>'
        f'{rendered}'
        f'<div class="comments-footer">✦ FREQUENCY LOG END // USE [COMMENTS WINDOW] TO VOTE & REPLY</div>'
        f'</div></details>'
    )
    return (
        f'<div class="card" style="--i:{n}"><div class="pic"><img alt="" src="{art(p["title"], p["subreddit"])}">{img}'
        f'<span class="tg">IMG {i+1:02d} // {tag}</span><span class="rc">● REC</span></div><div class="bd">'
        f'<div class="l"><span>✦ r/{e(p["subreddit"])}</span><span>TRK {i+1:03d}</span></div>'
        f'<h3>{e(p["title"])}</h3><p>{e(p["selftext"])}</p>'
        f'<small>u/{e(p["author"])} · ▲ {sc} · 💬 {cm} · CLICK [COMMENTS WINDOW] FOR FULL THREAD ▾</small>'
        f'{drawer}</div></div>'
    )


@st.dialog("TRANSMISSION TERMINAL // COMMENTS WINDOW")
def open_comments_window(p, idx):
    e = html.escape
    sub = p.get("subreddit", "all")
    comments = p.get("comments", [])
    atm_type, atm_color, atm_desc = subreddit_atmosphere(sub)

    st.markdown(
        f'<div class="side-post-header" data-subreddit="{e(sub)}">'
        f'<div style="display:flex; justify-content:space-between; font-size:10px; color:var(--cyan); margin-bottom:4px;">'
        f'<span>✦ r/{e(sub)}</span><span>LOG #{idx+1:03d} · ▲ {p.get("score", 0)} PTS</span></div>'
        f'<h4>{e(p.get("title", ""))}</h4>'
        f'<p style="font-size:11px; color:#b9b6d4; line-height:1.5; margin:4px 0 6px;">{e(p.get("selftext", ""))}</p>'
        f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:4px;">'
        f'<span style="font-size:9px; color:var(--dim);">u/{e(p.get("author", "anonymous"))} · 💬 {len(comments)} SIGNALS</span>'
        f'<div class="side-genre-badge" style="border-color:{atm_color}; color:{atm_color};">⚡ AUDIO SYNC: {atm_type} [{atm_desc}]</div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(f'<div class="cap">TRANSMISSION FREQUENCIES ({len(comments)}) »</div>', unsafe_allow_html=True)

    if not comments:
        st.markdown('<div class="plain">NO SIGNALS RECORDED ON THIS FREQUENCY YET.</div>', unsafe_allow_html=True)
    else:
        for c_i, c in enumerate(comments):
            st.markdown(render_comment_card(c), unsafe_allow_html=True)
            v1, v2 = st.columns(2, gap="small")
            with v1:
                if st.button("▲ UPVOTE (+1)", key=f"win_up_{idx}_{c_i}"):
                    c["score"] = c.get("score", 0) + 1
                    st.rerun()
            with v2:
                if st.button("▼ DOWNVOTE (-1)", key=f"win_dn_{idx}_{c_i}"):
                    c["score"] = c.get("score", 0) - 1
                    st.rerun()

    st.markdown('<div class="hazard" style="height:6px; margin:14px 0 10px;"></div>', unsafe_allow_html=True)
    st.markdown('<div class="cap">BROADCAST SIGNAL TO THREAD »</div>', unsafe_allow_html=True)
    with st.form(f"win_form_{idx}", clear_on_submit=True):
        r_body = st.text_area("SIGNAL MESSAGE", placeholder="Transmit your response...", label_visibility="collapsed", height=70)
        col_a, col_s = st.columns([1.2, 1.0])
        with col_a:
            r_author = st.text_input("CALLSIGN", value="guest_operator", label_visibility="collapsed")
        with col_s:
            if st.form_submit_button("BROADCAST ✦", use_container_width=True) and r_body.strip():
                p.setdefault("comments", []).append({
                    "author": r_author.strip() or "guest_operator",
                    "score": 1,
                    "time": "just now",
                    "body": r_body.strip(),
                })
                p["num_comments"] = len(p["comments"])
                st.rerun()


def render_spotify_deck():
    st.markdown(
        '<div style="background:#17171e; border:2px solid #00f5ff; padding:12px; '
        'clip-path:polygon(0 0,calc(100% - 26px) 0,100% 26px,100% 100%,26px 100%,0 calc(100% - 26px)); position:relative;">'
        '<div style="height:8px; background:repeating-linear-gradient(135deg,#00f5ff 0 8px,#0c0c10 8px 16px); margin-bottom:10px;"></div>'
        '<div style="display:flex; justify-content:space-between; font-size:9px; letter-spacing:.18em; color:#8b88a8; margin-bottom:8px;">'
        '<span>SPOTIFY DECK // STREAM</span><span style="color:#ff3fa4">&#9679; LINKED</span></div>',
        unsafe_allow_html=True,
    )
    spotify_uri = st.text_input("Spotify Playlist / Track URI or URL", value="https://open.spotify.com/album/0ErRTuEFNp7E7Yp8iWLSkw")
    try:
        if "open.spotify.com" in spotify_uri:
            parts = spotify_uri.split("?")[0].split("/")
            item_type, item_id = parts[-2], parts[-1]
        else:
            item_type, item_id = spotify_uri.split(":")[-2:]
        embed_url = f"https://open.spotify.com/embed/{item_type}/{item_id}?utm_source=generator&theme=0"
        components.iframe(embed_url, height=380, scrolling=False)
    except Exception:
        components.iframe("https://open.spotify.com/embed/playlist/37i9dQZF1DXcBWIGoYBM5M?utm_source=generator&theme=0", height=380, scrolling=False)
    st.markdown('<div class="note" style="margin-top:10px; font-size:9px; color:#8b88a8; letter-spacing:.08em;">DIRECT EMBED STREAM // CLIPPED VIA SPOTIFY API.</div></div>', unsafe_allow_html=True)


def render_feed_view(per):
    fc1, fc2, fc3, fc4 = st.columns([1.4, 1.1, 1.1, 1.0], gap="small")
    with fc1:
        feed_q = st.text_input(
            "FILTER POSTS",
            placeholder="Search title, text, author...",
            label_visibility="collapsed",
            key="feed_filter_q",
        ).strip().lower()
    with fc2:
        sub_opts = ["ALL SUBS"] + sorted({str(p.get("subreddit", "all")) for p in posts}, key=str.lower)
        sub_pick = st.selectbox("SUBREDDIT", sub_opts, label_visibility="collapsed", key="feed_filter_sub")
    with fc3:
        sort_pick = st.selectbox(
            "SORT POSTS",
            ["HOT (DEFAULT)", "TOP (SCORE)", "MOST DISCUSSED", "LOWEST SCORE", "SUBREDDIT (A-Z)"],
            label_visibility="collapsed",
            key="feed_sort_mode",
        )
    with fc4:
        type_pick = st.selectbox(
            "POST TYPE",
            ["ALL POSTS", "HAS IMAGE", "SVG / TEXT ONLY", "SAVED ONLY"],
            label_visibility="collapsed",
            key="feed_filter_type",
        )

    is_filtered = bool(feed_q or sub_pick != "ALL SUBS" or type_pick != "ALL POSTS")
    indexed = list(enumerate(posts))

    if is_filtered:
        filtered = []
        for orig_i, p in indexed:
            if sub_pick != "ALL SUBS" and str(p.get("subreddit", "")) != sub_pick:
                continue
            has_img = bool(p.get("image")) and not S.force_svg_fallback
            if type_pick == "HAS IMAGE" and not has_img:
                continue
            if type_pick == "SVG / TEXT ONLY" and has_img:
                continue
            if type_pick == "SAVED ONLY" and p.get("title") not in S.saved:
                continue
            if feed_q:
                hay = " ".join([
                    str(p.get("title", "")),
                    str(p.get("selftext", "")),
                    str(p.get("author", "")),
                    str(p.get("subreddit", "")),
                ]).lower()
                if feed_q not in hay:
                    continue
            filtered.append((orig_i, p))
    else:
        filtered = indexed

    if sort_pick == "TOP (SCORE)":
        filtered.sort(key=lambda pair: pair[1].get("score") or 0, reverse=True)
    elif sort_pick == "MOST DISCUSSED":
        filtered.sort(key=lambda pair: len(pair[1].get("comments", [])) or (pair[1].get("num_comments") or 0), reverse=True)
    elif sort_pick == "LOWEST SCORE":
        filtered.sort(key=lambda pair: pair[1].get("score") or 0)
    elif sort_pick == "SUBREDDIT (A-Z)":
        filtered.sort(key=lambda pair: str(pair[1].get("subreddit", "")).lower())

    with st.container(height=660, key="feedscroll", border=False):
        needed = S.block * per
        if not is_filtered and sort_pick == "HOT (DEFAULT)" and needed > len(posts):
            posts.extend(generate_lorem_posts(needed - len(posts), start_idx=len(posts)))
            filtered = list(enumerate(posts))

        shown = filtered[:needed]
        if not shown:
            st.markdown('<div class="plain" style="text-align:center;">NO POSTS MATCH YOUR CURRENT FILTER.</div>', unsafe_allow_html=True)
        for vis_i, (orig_i, p) in enumerate(shown):
            st.markdown(card(p, orig_i, vis_i % per), unsafe_allow_html=True)
            done = p["title"] in S.saved
            c_save, c_win = st.columns(2, gap="small")
            with c_save:
                if st.button("SAVED ✦" if done else "SAVE TO MEM.", key=f"s_{orig_i}"):
                    S.saved.remove(p["title"]) if done else S.saved.append(p["title"])
                    st.rerun()
            with c_win:
                cm_cnt = len(p.get("comments", []))
                if st.button(f"COMMENTS WINDOW 💬 ({cm_cnt})", key=f"w_{orig_i}"):
                    open_comments_window(p, orig_i)
            if (vis_i + 1) % per == 0:
                st.markdown('<div class="gap"></div>', unsafe_allow_html=True)

        beyond_base = len(shown) >= len(SAMPLE) and not is_filtered
        if beyond_base:
            st.markdown(
                '<div class="plain" style="text-align:center; margin-bottom:8px;">'
                'BEYOND END OF TAPE // DYNAMIC LOREM IPSUM GENERATOR ACTIVE'
                '</div>',
                unsafe_allow_html=True,
            )
        if not is_filtered or len(shown) < len(filtered):
            st.markdown(loading_spool_animation(active=S.spooling), unsafe_allow_html=True)
            msg = st.empty()
            btn_label = "▶ GENERATE MORE (LOREM TAPE)" if beyond_base else "▶ LOAD NEXT SIDE"
            if st.button(btn_label, use_container_width=True, disabled=S.spooling):
                S.spooling = True
                st.rerun()
            if S.spooling:
                for sec in range(3, 0, -1):
                    msg.markdown(f"<p class='cap' style='text-align:center'>ROLLING UP TAPE ... {sec}</p>", unsafe_allow_html=True)
                    time.sleep(1)
                S.spooling = False
                S.block += 1
                if not is_filtered and S.block * per > len(posts):
                    posts.extend(generate_lorem_posts(S.block * per - len(posts), start_idx=len(posts)))
                st.rerun()


def _format_sync_subs(raw_subs):
    out = []
    for s in raw_subs or []:
        sl = str(s).strip().lower()
        if sl in ("all", "*"):
            out.append("ALL SUBS (ANY)")
        elif sl == "random":
            out.append("RANDOM SUBS (SHUFFLE)")
        else:
            out.append(f"r/{s}")
    return ", ".join(out) or "ALL SUBS (ANY)"


def _drum_grid(drums):
    rows = []
    for label, key in (("KICK ", "kicks"), ("SNARE", "snares"), ("HAT  ", "hats")):
        hits = set((drums or {}).get(key, []))
        cells = "".join("●" if i in hits else "·" for i in range(16))
        rows.append(f"{label}: {cells}")
    return "\n".join(rows)


def _load_sheet_into_maker(sh, title_suffix=""):
    """Copy a sheet's properties into session_state keys for the visual Sheet Maker."""
    S["mk_title"] = f"{sh.get('title', 'Custom Sheet')}{title_suffix}"
    S["mk_artist"] = sh.get("artist", "Custom Synth")
    mood_opts = ["ambient", "lofi", "dreamy", "calm", "loading", "intermission", "cyber", "breakbeat", "experimental", "studio", "technical", "nostalgic", "uplifting"]
    S["mk_mood"] = sh.get("mood", "lofi") if sh.get("mood") in mood_opts else "lofi"
    S["mk_bpm"] = max(55, min(170, int(sh.get("bpm", 88))))
    S["mk_meter"] = sh.get("meter", "4/4") if sh.get("meter") in ["4/4", "3/4", "6/8", "5/4", "7/8"] else "4/4"
    S["mk_arp"] = sh.get("arp_mode", "up") if sh.get("arp_mode") in ["up", "down", "pingpong", "random"] else "up"
    S["mk_swing"] = float(sh.get("swing", 0.05))
    S["mk_cutoff"] = max(400, min(3000, int(sh.get("cutoff", 1050))))

    raw_subs = [str(x).strip() for x in (sh.get("subreddits") or [])]
    low_subs = [x.lower() for x in raw_subs]
    if "all" in low_subs or "*" in low_subs:
        S["mk_sub_mode"] = "ALL SUBS (all)"
        S["mk_subs_txt"] = "VaporwaveAesthetics, CozyPlaces"
    elif "random" in low_subs:
        S["mk_sub_mode"] = "RANDOM SUBS (random)"
        S["mk_subs_txt"] = "VaporwaveAesthetics, CozyPlaces"
    else:
        S["mk_sub_mode"] = "CUSTOM SUBS"
        S["mk_subs_txt"] = ", ".join(raw_subs) or "ambientmusic, slowliving"

    inst = sh.get("instruments") or {}
    S["mk_pad_inst"] = inst.get("pad", "warm_pad")
    S["mk_bass_inst"] = inst.get("bass", "sub_sine")
    S["mk_keys_inst"] = inst.get("keys", "rhodes_ep")
    S["mk_mel_inst"] = inst.get("melody", "soft_lead")

    vols = sh.get("volumes") or {}
    S["mk_pad_vol"] = int(vols.get("pad", 50))
    S["mk_bass_vol"] = int(vols.get("bass", 100))
    S["mk_beat_vol"] = int(vols.get("beat", 100))
    S["mk_keys_vol"] = int(vols.get("keys", 100))
    S["mk_mel_vol"] = int(vols.get("melody", 100))

    bars = sh.get("bars") or []
    S["mk_num_bars"] = max(1, min(4, len(bars) or 2))
    for bi in range(4):
        b = bars[bi] if bi < len(bars) else {}
        cname = b.get("name", "Am9")
        S[f"mk_bar_chord_{bi}"] = cname if cname in CHORD_PRESETS else "Custom"
        S[f"mk_bar_bass_{bi}"] = str(b.get("bass", "A1"))
        S[f"mk_bar_pad_{bi}"] = ", ".join(str(x) for x in (b.get("pad") or ["A2", "C3", "E3", "G3", "B3"]))
        S[f"mk_bar_keys_{bi}"] = ", ".join(str(x) for x in (b.get("keys") or ["E4", "G4", "A4", "B4", "C5"]))
        S[f"mk_bar_mel_{bi}"] = format_melody_line(b.get("melody"))


def _load_blank_into_maker():
    """Reset Sheet Maker fields to a clean blank sheet template."""
    S["mk_title"] = ""
    S["mk_artist"] = ""
    S["mk_mood"] = "lofi"
    S["mk_bpm"] = 88
    S["mk_meter"] = "4/4"
    S["mk_arp"] = "up"
    S["mk_swing"] = 0.05
    S["mk_cutoff"] = 1050
    S["mk_sub_mode"] = "CUSTOM SUBS"
    S["mk_subs_txt"] = ""
    S["mk_pad_inst"] = "warm_pad"
    S["mk_bass_inst"] = "sub_sine"
    S["mk_keys_inst"] = "rhodes_ep"
    S["mk_mel_inst"] = "soft_lead"
    S["mk_pad_vol"] = 50
    S["mk_bass_vol"] = 100
    S["mk_beat_vol"] = 100
    S["mk_keys_vol"] = 100
    S["mk_mel_vol"] = 100
    S["mk_num_bars"] = 2
    for bi in range(4):
        S[f"mk_bar_chord_{bi}"] = "Custom"
        S[f"mk_bar_bass_{bi}"] = ""
        S[f"mk_bar_pad_{bi}"] = ""
        S[f"mk_bar_keys_{bi}"] = ""
        S[f"mk_bar_mel_{bi}"] = format_melody_line([])


def _init_maker_defaults():
    if "mk_title" not in S:
        _load_blank_into_maker()


@st.dialog("SHEET MUSIC INSPECTOR", width="large")
def open_sheet_window(sh, idx_s):
    e = html.escape
    title = sh.get("title", "Untitled")
    artist = sh.get("artist", "Custom")
    chords = " → ".join(b.get("name", "?") for b in sh.get("bars", []))
    subs = _format_sync_subs(sh.get("subreddits", []))
    inst = sh.get("instruments") or {}
    vols = sh.get("volumes") or {}
    mix_line = " · ".join(
        f"{k.upper()}: {inst.get(k, 'drum') if k != 'beat' else 'kit'} ({vols.get(k, 50 if k == 'pad' else 100)}%)"
        for k in ("pad", "bass", "beat", "keys", "melody")
    )

    st.markdown(
        f'<div class="side-post-header">'
        f'<div style="display:flex; justify-content:space-between; font-size:12px; color:var(--cyan); margin-bottom:4px;">'
        f'<span>✦ SHEET #{idx_s+1:02d} · {e(str(sh.get("mood", "custom")).upper())}</span>'
        f'<span>{sh.get("bpm", 90)} BPM · {e(sh.get("meter", "4/4"))} · ARP {e(str(sh.get("arp_mode", "up")).upper())}</span></div>'
        f'<h4 style="font-size:24px;">{e(title)} — {e(artist)}</h4>'
        f'<div style="font-size:13px; color:#cbd2e1; line-height:1.6; margin-top:6px;">'
        f'<b>PROGRESSION:</b> <span style="color:var(--yellow)">{e(chords)}</span><br>'
        f'<b>INSTRUMENTS &amp; MIX:</b> <span style="color:var(--cyan)">{e(mix_line)}</span><br>'
        f'<b>SYNC SUBS:</b> {e(subs)} · <b>SWING:</b> {sh.get("swing", 0)} · <b>LPF:</b> {sh.get("cutoff", 950)} Hz · <b>FILE:</b> <code>{e(sh.get("_file", "fallback"))}</code>'
        f'</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="cap" style="font-size:12px;">BARS &amp; MELODY DETAILS »</div>', unsafe_allow_html=True)
    for bi, bar in enumerate(sh.get("bars", [])):
        pad_notes = ", ".join(str(x) for x in bar.get("pad", []))
        key_notes = ", ".join(str(x) for x in bar.get("keys", []))
        mel_line = format_melody_line(bar.get("melody"))
        st.markdown(
            f'<div class="sheet-bar-row">'
            f'<b style="color:var(--yellow); font-size:14px;">BAR {bi+1}: {e(str(bar.get("name", "?")))}</b> '
            f'<span style="color:var(--cyan);">(BASS: <code>{e(str(bar.get("bass", "?")))}</code>)</span><br>'
            f'<b>PAD:</b> <code>{e(pad_notes)}</code><br>'
            f'<b>KEYS:</b> <code>{e(key_notes)}</code><br>'
            f'<span class="sheet-step-grid">MEL: {e(mel_line)}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="cap" style="font-size:12px; margin-top:8px;">DRUM PATTERN (16 STEPS) »</div>', unsafe_allow_html=True)
    st.markdown(f'<pre class="sheet-step-grid" style="display:block; font-size:13px; margin-bottom:10px;">{e(_drum_grid(sh.get("drums")))}</pre>', unsafe_allow_html=True)

    if st.button(
        "⎘ CLONE INTO SHEET MAKER",
        key=f"win_clone_{idx_s}",
        use_container_width=True,
        on_click=_load_sheet_into_maker,
        args=(sh, " (Remix)"),
    ):
        st.toast(f"Loaded '{title}' into Sheet Maker!", icon="🎵")
        st.rerun()

    st.markdown('<div class="cap" style="font-size:12px; margin-top:10px;">COPY YAML (USE TOP-RIGHT COPY BUTTON) »</div>', unsafe_allow_html=True)
    st.code(sheet_to_yaml(sh), language="yaml")


def render_sheets_view():
    _init_maker_defaults()
    st.markdown(
        f'<div class="plain" style="margin-bottom:10px;">'
        f'MUSIC SHEETS LIBRARY: <b style="color:var(--yellow)">{len(sheets)} SHEETS</b> in <code>{html.escape(str(SHEETS_DIR))}</code><br>'
        f'Press any music sheet below to open its full-size inspector window with detailed chords, notes, drum grid, and copy/clone controls.'
        f'</div>',
        unsafe_allow_html=True,
    )

    fc1, fc2, fc3 = st.columns([1.6, 1.0, 0.8])
    with fc1:
        q = st.text_input("SEARCH SHEETS", placeholder="Search title, mood, or subreddit...", label_visibility="collapsed", key="sheet_search").strip().lower()
    with fc2:
        moods = ["ALL MOODS"] + sorted({str(sh.get("mood", "custom")).lower() for sh in sheets})
        mood_pick = st.selectbox("FILTER MOOD", moods, label_visibility="collapsed", key="sheet_mood_filter")
    with fc3:
        if st.button("↻ RELOAD", use_container_width=True):
            st.rerun()

    filtered = []
    for idx_s, sh in enumerate(sheets):
        m_low = str(sh.get("mood", "custom")).lower()
        if mood_pick != "ALL MOODS" and m_low != mood_pick:
            continue
        hay = " ".join([
            str(sh.get("title", "")),
            str(sh.get("artist", "")),
            m_low,
            " ".join(str(x) for x in sh.get("subreddits", [])),
        ]).lower()
        if q and q not in hay:
            continue
        filtered.append((idx_s, sh))

    if not filtered:
        st.markdown('<div class="plain">NO SHEETS MATCH YOUR FILTER.</div>', unsafe_allow_html=True)
    else:
        with st.container(height=360, border=False):
            for idx_s, sh in filtered:
                title = sh.get("title", "Untitled")
                artist = sh.get("artist", "")
                bpm = sh.get("bpm", 90)
                meter = sh.get("meter", "4/4")
                mood = str(sh.get("mood", "custom")).upper()
                chords = " → ".join(b.get("name", "?") for b in sh.get("bars", []))
                subs = _format_sync_subs(sh.get("subreddits", []))
                if st.button(f"{idx_s+1:02d}. {title} — {artist}  |  {bpm} BPM · {meter} · {mood}", key=f"open_sh_{idx_s}", use_container_width=True):
                    open_sheet_window(sh, idx_s)
                st.markdown(f'<div class="sheet-row-meta">CHORDS: {html.escape(chords)} · SYNC: {html.escape(subs)}</div>', unsafe_allow_html=True)

    st.markdown('<div class="hazard" style="height:6px; margin:12px 0;"></div>', unsafe_allow_html=True)
    st.markdown('<div class="cap">INTUITIVE SHEET MUSIC MAKER »</div>', unsafe_allow_html=True)

    maker_mode = st.radio("MAKER MODE", ["VISUAL BUILDER", "RAW YAML"], horizontal=True, label_visibility="collapsed", key="maker_mode")

    if maker_mode == "VISUAL BUILDER":
        starter_opts = [-1] + list(range(len(sheets)))
        def _fmt_starter(i):
            if i == -1:
                return "00. BLANK SHEET (Start from Scratch)"
            return f"{i+1:02d}. {sheets[i].get('title', 'Sheet')}"
        def _on_starter_change():
            idx_pick = S.get("mk_starter_idx", -1)
            if idx_pick == -1:
                _load_blank_into_maker()
            elif 0 <= idx_pick < len(sheets):
                _load_sheet_into_maker(sheets[idx_pick], title_suffix=" (Remix)")
        st.selectbox(
            "START FROM EXISTING SHEET",
            starter_opts,
            format_func=_fmt_starter,
            key="mk_starter_idx",
            on_change=_on_starter_change,
        )

        sc1, sc2, sc3 = st.columns([1.4, 1.0, 0.8])
        with sc1:
            s_title = st.text_input("SHEET TITLE", placeholder="My Custom Lofi Sheet", key="mk_title")
        with sc2:
            s_artist = st.text_input("ARTIST / SOURCE", placeholder="Custom Synth", key="mk_artist")
        with sc3:
            s_mood = st.selectbox("MOOD", ["ambient", "lofi", "dreamy", "calm", "loading", "intermission", "cyber", "breakbeat", "experimental", "studio", "technical", "nostalgic", "uplifting"], key="mk_mood")

        sc4, sc5, sc6, sc7, sc8 = st.columns(5)
        with sc4:
            s_bpm = st.number_input("BPM", min_value=55, max_value=170, key="mk_bpm")
        with sc5:
            s_meter = st.selectbox("METER", ["4/4", "3/4", "6/8", "5/4", "7/8"], key="mk_meter")
        with sc6:
            s_arp = st.selectbox("ARP MODE", ["up", "down", "pingpong", "random"], key="mk_arp")
        with sc7:
            s_swing = st.slider("SWING", 0.0, 0.25, step=0.01, key="mk_swing")
        with sc8:
            s_cutoff = st.number_input("LPF (Hz)", min_value=400, max_value=3000, step=50, key="mk_cutoff")

        sub_c1, sub_c2, sub_c3 = st.columns([0.9, 1.4, 1.1])
        with sub_c1:
            s_sub_mode = st.selectbox("SYNC SUBS", ["CUSTOM SUBS", "ALL SUBS (all)", "RANDOM SUBS (random)"], key="mk_sub_mode")
        with sub_c2:
            s_subs = st.text_input("CUSTOM SUBREDDITS", key="mk_subs_txt", disabled=(s_sub_mode != "CUSTOM SUBS"))
        with sub_c3:
            drum_pick = st.selectbox("DRUM GROOVE", list(DRUM_PRESETS.keys()), key="mk_drum_preset")

        ic1, ic2, ic3, ic4 = st.columns(4)
        with ic1:
            s_pad = st.selectbox("PAD INSTRUMENT", ["warm_pad", "velvet_cloud", "amber_drone", "tape_strings", "organ_swell", "glass_choir", "dream_bell"], key="mk_pad_inst")
            v_pad = st.slider("PAD VOL %", 0, 100, key="mk_pad_vol")
        with ic2:
            s_bass = st.selectbox("BASS INSTRUMENT", ["sub_sine", "warm_sub", "upright_warm", "fm_pluck", "tape_bass", "mellow_sub"], key="mk_bass_inst")
            v_bass = st.slider("BASS VOL %", 0, 100, key="mk_bass_vol")
        with ic3:
            s_keys = st.selectbox("KEYS INSTRUMENT", ["rhodes_ep", "lofi_wurlitzer", "nylon_pluck", "felt_piano", "pluck_harp", "bell_fm", "kalimba_ep"], key="mk_keys_inst")
            v_keys = st.slider("KEYS VOL %", 0, 100, key="mk_keys_vol")
        with ic4:
            s_melody = st.selectbox("MELODY INSTRUMENT", ["soft_lead", "warm_ocarina", "silk_whistle", "cello_hum", "lofi_sine", "flute_air", "marimba_bell", "muted_horn", "music_box"], key="mk_mel_inst")
            v_mel = st.slider("MELODY VOL %", 0, 100, key="mk_mel_vol")
        v_beat = st.slider("BEAT / DRUMS VOL %", 0, 100, key="mk_beat_vol")

        st.markdown('<div class="cap" style="margin-top:6px;">CHORD PROGRESSION &amp; MELODY BARS (USE "." FOR RESTS) »</div>', unsafe_allow_html=True)
        num_bars = st.slider("NUMBER OF BARS", 1, 4, key="mk_num_bars")

        chord_choices = list(CHORD_PRESETS.keys()) + ["Custom"]
        built_bars = []
        for bi in range(num_bars):
            with st.container(border=True):
                bc1, bc2, bc3 = st.columns([1.1, 1.3, 0.8])
                with bc1:
                    chosen_chord = st.selectbox(f"BAR {bi+1} CHORD", chord_choices, key=f"mk_bar_chord_{bi}")
                with bc2:
                    if st.button(f"AUTO-FILL {chosen_chord} NOTES", key=f"mk_fill_{bi}", use_container_width=True) and chosen_chord in CHORD_PRESETS:
                        cp = CHORD_PRESETS[chosen_chord]
                        S[f"mk_bar_bass_{bi}"] = cp["bass"]
                        S[f"mk_bar_pad_{bi}"] = ", ".join(cp["pad"])
                        S[f"mk_bar_keys_{bi}"] = ", ".join(cp["keys"])
                        S[f"mk_bar_mel_{bi}"] = format_melody_line(generate_lofi_melody(chosen_chord))
                        st.rerun()
                with bc3:
                    if st.button("🎲 MELODY", key=f"mk_rand_{bi}", use_container_width=True):
                        S[f"mk_bar_mel_{bi}"] = format_melody_line(generate_lofi_melody(chosen_chord if chosen_chord in CHORD_PRESETS else "Am9"))
                        st.rerun()

                nc1, nc2, nc3 = st.columns([0.6, 1.2, 1.2])
                with nc1:
                    b_bass = st.text_input(f"BAR {bi+1} BASS", key=f"mk_bar_bass_{bi}")
                with nc2:
                    b_pad = st.text_input(f"BAR {bi+1} PAD NOTES", key=f"mk_bar_pad_{bi}")
                with nc3:
                    b_keys = st.text_input(f"BAR {bi+1} KEYS NOTES", key=f"mk_bar_keys_{bi}")
                b_mel = st.text_input(f"BAR {bi+1} MELODY (16 STEPS)", key=f"mk_bar_mel_{bi}")

                built_bars.append({
                    "name": chosen_chord if chosen_chord != "Custom" else f"Bar{bi+1}",
                    "bass": b_bass.strip() or "A1",
                    "pad": [x.strip() for x in b_pad.split(",") if x.strip()] or ["A2", "C3", "E3", "G3"],
                    "keys": [x.strip() for x in b_keys.split(",") if x.strip()] or ["E4", "G4", "A4", "C5"],
                    "melody": parse_melody_line(b_mel),
                })

        if s_sub_mode == "ALL SUBS (all)":
            parsed_subs = ["all"]
        elif s_sub_mode == "RANDOM SUBS (random)":
            parsed_subs = ["random"]
        else:
            parsed_subs = [x.strip() for x in s_subs.split(",") if x.strip()]

        draft_sheet = {
            "title": s_title.strip() or "Custom Sheet",
            "artist": s_artist.strip() or "Custom Synth",
            "mood": s_mood,
            "subreddits": parsed_subs,
            "instruments": {"pad": s_pad, "bass": s_bass, "keys": s_keys, "melody": s_melody},
            "volumes": {"pad": int(v_pad), "bass": int(v_bass), "beat": int(v_beat), "keys": int(v_keys), "melody": int(v_mel)},
            "bpm": int(s_bpm),
            "meter": s_meter,
            "swing": float(s_swing),
            "cutoff": int(s_cutoff),
            "arp_mode": s_arp,
            "drums": DRUM_PRESETS[drum_pick],
            "bars": built_bars,
        }
        if st.button("SAVE SHEET TO LIBRARY ✦", use_container_width=True, key="save_visual_sheet"):
            saved_path = save_sheet(draft_sheet)
            st.success(f"Saved sheet: {saved_path.name}")
            time.sleep(0.3)
            st.rerun()
    else:
        raw_default = sheet_to_yaml(sheets[0])
        raw_text = st.text_area("FULL SHEET YAML", value=raw_default, height=280, key="mk_raw_yaml")
        if st.button("SAVE RAW YAML SHEET ✦", use_container_width=True, key="save_raw_sheet"):
            try:
                parsed = yaml.safe_load(raw_text)
                if not isinstance(parsed, dict) or not parsed.get("bars"):
                    raise ValueError("Sheet YAML must be a mapping with a non-empty 'bars' list.")
                saved_path = save_sheet(parsed)
                st.success(f"Saved YAML sheet: {saved_path.name}")
                time.sleep(0.3)
                st.rerun()
            except Exception as ex:
                st.error(f"Invalid sheet YAML: {ex}")


def render_settings_view():
    S.per = st.select_slider("POSTS PER SIDE", list(range(2, 61)), value=S.per)

    def _sync_dev_mode():
        S["_dev_mode"] = bool(S.get("dev_mode", False))

    st.toggle("DEV MODE", value=bool(S.get("_dev_mode", False)), key="dev_mode", on_change=_sync_dev_mode)
    st.markdown(
        f'<div class="plain" style="margin-bottom:10px;">'
        f'MUSIC FOLDER: <b style="color:var(--yellow)">{html.escape(str(MUSIC_DIR))}</b> ({len(tracks)} TRACKS)<br>'
        f'MUSIC SHEETS: <b style="color:var(--yellow)">{html.escape(str(SHEETS_DIR))}</b> ({len(sheets)} YAML SHEETS)<br>'
        f'COVER SEARCH: <b style="color:var(--yellow)">{"SPOTIFY ON" if has_keys() else "SPOTIFY OFF"}</b><br>'
        f'FEED SOURCE: <b style="color:var(--cyan)">{html.escape(SRC or "SAMPLE PLACEHOLDER DATA")}</b><br>'
        f'SVG FALLBACK CARDS: <b style="color:var(--magenta)">{svg_count} / {len(posts)}</b></div>',
        unsafe_allow_html=True,
    )
    if st.button("RE-SEARCH COVERS"):
        clear_cover_cache()
        st.rerun()
    if st.button("RELOAD DEFAULT SAMPLE POSTS"):
        S.posts = copy.deepcopy(SAMPLE)
        S.live = False
        st.rerun()

    if DEV_MODE:
        st.markdown('<div class="hazard" style="height:6px; margin:12px 0;"></div>', unsafe_allow_html=True)
        st.markdown('<div class="cap">DEV ONLY // LIVE BROWSER EXAMPLE PULLER »</div>', unsafe_allow_html=True)
        b_posts, b_meta = load_browser_posts()
        c_posts, c_meta = load_reddit_cache()
        b_src = b_meta.get("source_url") or "None yet"
        st.markdown(
            f'<div class="plain" style="margin-bottom:8px;">'
            f'DEV BRIDGE: <b style="color:var(--cyan)">http://127.0.0.1:{bridge_port}/reddit</b><br>'
            f'PULLED BROWSER POSTS: <b style="color:var(--yellow)">{len(b_posts)}</b> · OFFLINE CACHE: <b style="color:var(--yellow)">{len(c_posts)}</b> · SOURCE: <code>{html.escape(b_src)}</code><br>'
            f'1. Paste the Tampermonkey script below and open <code>old.reddit.com</code> or <code>www.reddit.com</code>.<br>'
            f'2. Click <b>✦ DEV: PULL ALL POSTS</b> (paginates up to ~1,000 unique posts).<br>'
            f'3. Click <b>PULL INTO FEED</b> or <b>EXPORT AS EXAMPLE JSON</b> (<code>sample_reddit_posts.json</code>).'
            f'</div>',
            unsafe_allow_html=True,
        )
        
        st.toggle("PREVIEW SVG FALLBACK ART", key="force_svg_fallback")
        
        bc1, bc2, bc3 = st.columns(3)
        with bc1:
            if st.button("🔄 PULL INTO FEED", use_container_width=True, key="settings_pull_browser"):
                if b_posts:
                    S.posts = b_posts
                    S.live = True
                    S.block = 1
                    get_posts.clear()
                    S["dev_pull_feedback"] = ("success", f"Pulled {len(b_posts)} unique posts from dev bridge into the feed!")
                    st.rerun()
                else:
                    msg_err = f"Pull failed: no posts received yet on the dev bridge (http://127.0.0.1:{bridge_port}/reddit)."
                    S["dev_pull_feedback"] = ("error", msg_err)
                    st.toast(msg_err, icon="⚠️")
        with bc2:
            if st.button("📦 EXPORT EXAMPLE JSON", use_container_width=True, key="settings_export_example"):
                pool = b_posts or c_posts or posts
                n_exp = export_example_posts(pool)
                S["dev_pull_feedback"] = ("success", f"Exported {n_exp} unique posts to sample_reddit_posts.json!")
        with bc3:
            if st.button("CLEAR DEV CACHES", use_container_width=True, key="settings_clear_browser"):
                clear_browser_posts()
                clear_reddit_cache()
                get_posts.clear()
                S.posts = copy.deepcopy(SAMPLE)
                S.live = False
                S["dev_pull_feedback"] = ("info", "Cleared dev caches and restored default sample posts.")
                st.rerun()

        fb = S.pop("dev_pull_feedback", None)
        if fb:
            kind, msg_txt = fb
            if kind == "success":
                st.success(msg_txt)
            elif kind == "error":
                st.error(msg_txt)
            else:
                st.info(msg_txt)

        st.code(build_userscript(bridge_port), language="javascript")

# --- Main Header & Layout ---
offline_label = f"OFFLINE // CACHED REDDIT ({len(posts)} POSTS)" if (posts and posts[0].get("src") == "CACHE") else "OFFLINE // SAMPLE + SVG FALLBACK"
st.markdown(
    f'<div class="top"><span class="badge">FORMICAPUNK®</span><span class="title">Feed <span class="os">✦ OS</span></span></div>'
    f'<div class="mini"><span>[ SLOW MODE ]</span><span class="pill">2026</span><span class="hex">DECEMBER</span>'
    f'<span>TAPE: LOCAL CACHE // {len(tracks):02d} TRK</span>'
    f'<span class="live">● {("LIVE // " + SRC) if live else offline_label}</span></div>',
    unsafe_allow_html=True,
)

c1, c2, c3 = st.columns([1.3, 1.05, 3.25], gap="medium")

with c1:
    with st.container(key="audiomode"):
        S.player_mode = st.radio(
            "AUDIO SOURCE",
            ["CASSETTE DECK", "SPOTIFY EMBED", "SCROLL SYNTH", "SONIC DECK"],
            horizontal=True,
            label_visibility="collapsed",
            key="player_mode_select",
        )
    if S.player_mode == "CASSETTE DECK":
        components.html(player_html(tracks, MUSIC_DIR), height=830, scrolling=False)
    elif S.player_mode == "SCROLL SYNTH":
        components.html(scroll_proto_html(live_feed=live, feed_source=SRC or "SAMPLE", svg_count=svg_count, total_posts=len(posts)), height=830, scrolling=False)
    elif S.player_mode == "SONIC DECK":
        components.html(sonic_deck_html(sheets=sheets), height=880, scrolling=False)
    else:
        render_spotify_deck()

with c2:
    with st.container(key="menu"):
        st.markdown('<div class="cap">SELECT* »</div>', unsafe_allow_html=True)
        view = st.radio("Menu", ["FEED", "SHEETS", "SETTINGS", "MEM. CARD", "NOTEPAD", "CREDITS"], label_visibility="collapsed")
        st.markdown('<div class="hazard"></div><div class="cap">MODULAR PATTERN ▸</div>', unsafe_allow_html=True)

with c3:
    with st.container(key="stage"):
        per = S.per
        total = -(-len(posts) // per)
        if view == "FEED":
            st.markdown(f'<div class="stats"><div class="tile">SIDE<b>{min(S.block, total):02d}/{total:02d}</b></div><div class="tile">SAVED<b>{len(S.saved):02d}</b></div></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="cap">{view} »</div>', unsafe_allow_html=True)
        if view == "FEED":
            render_feed_view(per)
        elif view == "SHEETS":
            render_sheets_view()
        elif view == "SETTINGS":
            render_settings_view()
        elif view == "MEM. CARD":
            if not S.saved:
                st.markdown('<div class="plain">NO DATA ON CARD.</div>', unsafe_allow_html=True)
            for t_ in S.saved:
                st.markdown(f'<div class="plain" style="margin-bottom:8px">✦ {html.escape(t_)}</div>', unsafe_allow_html=True)
        elif view == "NOTEPAD":
            st.text_area("Write whatever you want here.", key="note", height=260)
        else:
            st.markdown(
                '<div class="plain">'
                'Visual direction: Inspired by <em>Zenless Zone Zero</em>\'s CRT-and-hazard-stripe interface and urban cassette futurism, alongside the Frutiger Aero, Nintendo, and Dreamcast aesthetics of <a href="https://www.youtube.com/watch?v=d3KfkKXRDzk" target="_blank">Sanctuary OS</a> by <strong>Dusqk</strong>.<br><br>'
                '<strong>Audio Evolution (DE2 &rarr; Prototype &rarr; DE3):</strong><br>'
                '&bull; <b>CASSETTE DECK &amp; SPOTIFY EMBED (DE2):</b> Static pacing via local MP3 cache or Spotify iframe.<br>'
                '&bull; <b>SCROLL SYNTH (Early Prototype):</b> Unthrottled scroll-velocity-to-tempo synthesis demonstrating erratic BPM spikes during auto-scroll and RSS/SVG fallback layout height shifts.<br>'
                '&bull; <b>SONIC DECK (DE3 Tuner):</b> Dampened tempo controller with YAML music sheet sampling, 5-layer synth, LFO filter, and interactive comment resonance.<br><br>'
                '<strong>AI Development Disclosure:</strong><br>'
                'AI assistance was used primarily in building and refining the UI of the software, primarily of the Sonic Deck (tuner layout, floating tooltip drawer, responsive sizing, and Web Audio synth voices), the scrolling feed cards and comments drawer, as well as supporting styling, YAML sheet tooling, and documentation.'
                '</div>',
                unsafe_allow_html=True,
            )
            st.markdown('<iframe width="100%" height="400" src="https://www.youtube.com/embed/d3KfkKXRDzk" title="Sanctuary OS Showcase" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>', unsafe_allow_html=True)

st.markdown('<div class="status"><span>WORLDWIDE (SX)</span><span>MODULAR PATTERN ▸</span><span>SIDE A ◂▸ SIDE B</span><span>01:45:51</span></div>', unsafe_allow_html=True)
