import os
import socket
import cv2
from flask import Flask, jsonify, send_from_directory, render_template_string, send_file

app = Flask(__name__)
PORT = 3000
VIDEO_DIR = 'videos'
THUMB_DIR = '.thumbnails'
BACKDROP_DIR = 'backdrop'
SOUND_DIR = 'sound'
LAUNCH_DIR = 'launch'

# ============================================================================
# ==================== BACKEND CONFIGURATION OPTION ==========================
# ============================================================================
BACKDROP_OPACITY = 1 

for folder in [VIDEO_DIR, THUMB_DIR, BACKDROP_DIR, SOUND_DIR, LAUNCH_DIR]:
    if not os.path.exists(folder):
        os.makedirs(folder)

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "localhost"

# ============================================================================
# ======================== FRONTEND: USER INTERFACE ==========================
# ============================================================================

FRONTEND_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Dashboard</title>
    <style>
        /* Global Styles */
        body { margin: 0; font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; background-color: #141414; color: #ffffff; overflow-x: hidden; }
        * { box-sizing: border-box; }

        /* --- 1. AUTOMATED LAUNCH ANIMATION CANVAS --- */
        #intro-animation { position: fixed; top: 0; left: 0; width: 100vw; height: 100dvh; background: #000000; z-index: 999999; display: flex; flex-direction: column; align-items: center; justify-content: center; overflow: hidden; }
        #intro-bg-video { position: absolute; top: 0; left: 0; width: 100%; height: 100%; object-fit: cover; z-index: 1; opacity: 0; transition: opacity 0.5s ease-in-out; }
        .intro-logo { color: #E50914; font-size: 6rem; font-weight: 900; letter-spacing: 8px; text-transform: uppercase; text-shadow: 0 0 30px rgba(229, 9, 20, 0.6); transform: scale(0.5); opacity: 0; filter: blur(10px); z-index: 2; position: relative; }
        .play-animation { animation: netflixTheatricalZoom 2.5s forwards cubic-bezier(0.5, 0, 0.1, 1); }
        @keyframes netflixTheatricalZoom {
            0% { transform: scale(0.6); opacity: 0; filter: blur(10px); letter-spacing: 4px; }
            15% { transform: scale(1); opacity: 1; filter: blur(0); letter-spacing: 8px; }
            75% { transform: scale(1.05); opacity: 1; filter: blur(0); text-shadow: 0 0 50px rgba(229, 9, 20, 0.8); }
            100% { transform: scale(3.5); opacity: 0; filter: blur(15px); }
        }

        /* --- 2. ACCOUNT PROFILE SELECTOR STYLE --- */
        #profile-selector { position: fixed; top: 0; left: 0; width: 100vw; height: 100dvh; background-color: #141414; z-index: 99999; display: none; flex-direction: column; align-items: center; justify-content: center; transition: opacity 0.5s ease; }
        .profile-heading { font-size: 2.5rem; margin-bottom: 40px; font-weight: 500; letter-spacing: 1px; }
        .profile-list { display: flex; gap: 30px; }
        .profile-card { text-align: center; cursor: pointer; }
        .profile-avatar { width: 110px; height: 110px; border-radius: 4px; margin-bottom: 15px; border: 3px solid transparent; display: flex; align-items: center; justify-content: center; font-size: 3rem; transition: border-color 0.2s, transform 0.2s; }
        .p-blue { background-color: #1ed760; } .p-red { background-color: #e50914; } .p-yellow { background-color: #f5c518; } .p-purple { background-color: #764abc; }
        .profile-card:hover .profile-avatar { border-color: #ffffff; transform: scale(1.05); }
        .profile-name { color: #808080; font-size: 1.1rem; transition: color 0.2s; }
        .profile-card:hover .profile-name { color: #ffffff; }

        /* --- 3. DASHBOARD MAIN UI STYLE --- */
        #browse-container { display: none; }
        nav { position: fixed; top: 0; width: 100%; padding: 20px 40px; display: flex; align-items: center; z-index: 1000; background: transparent; transition: background-color 0.3s ease; }
        nav.scrolled { background-color: #141414; }
        .logo { color: #E50914; font-size: 24px; font-weight: bold; text-transform: uppercase; letter-spacing: 2px; margin-right: 40px; }
        
        /* DYNAMIC NAV FILTERS */
        .nav-filters-container { display: flex; gap: 20px; overflow-x: auto; white-space: nowrap; scrollbar-width: none; flex-grow: 1; }
        .nav-filters-container::-webkit-scrollbar { display: none; }
        .filter-opt { font-size: 1.05rem; color: #b3b3b3; cursor: pointer; transition: 0.3s; font-weight: 500; padding-bottom: 4px; border-bottom: 2px solid transparent; }
        .filter-opt:hover { color: #ffffff; }
        .filter-opt.active { color: #ffffff; font-weight: bold; border-bottom: 2px solid #E50914; }

        .nav-profile { display: flex; align-items: center; gap: 10px; font-weight: bold; margin-left: auto; }
        .nav-avatar { width: 32px; height: 32px; border-radius: 4px; }

        .hero { position: relative; width: 100%; aspect-ratio: 21 / 9; max-height: 85vh; display: flex; align-items: center; padding: 0 40px; background-color: #141414; overflow: hidden; }
        .hero-backdrop-grid { position: absolute; top: 0; left: 0; width: 100%; height: 100%; display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 10px; z-index: 0; transform: scale(1.02); opacity: /*BACKDROP_OPACITY_PLACEHOLDER*/; }
        .hero-backdrop-grid img { width: 100%; height: 100%; object-fit: cover; border-radius: 4px; }
        .hero-overlay { position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: linear-gradient(to right, #141414 20%, rgba(20,20,20,0.4) 70%, #141414 100%); z-index: 1; }
        .hero-content { max-width: 50%; z-index: 2; position: relative; }
        .hero-title { font-size: 3rem; margin-bottom: 10px; text-shadow: 2px 2px 4px rgba(0,0,0,0.5); line-height: 1.1; }
        .hero-description { font-size: 1.1rem; margin-bottom: 20px; line-height: 1.5; text-shadow: 1px 1px 2px rgba(0,0,0,0.5); }
        .btn { padding: 10px 25px; font-size: 1.1rem; font-weight: bold; border: none; border-radius: 4px; cursor: pointer; display: flex; align-items: center; gap: 8px; transition: opacity 0.2s; }
        .btn:hover { opacity: 0.8; }
        .btn-play { background-color: white; color: black; }
        .hero-fade-bottom { position: absolute; bottom: 0; left: 0; width: 100%; height: 25%; background: linear-gradient(to top, #141414 0%, transparent 100%); z-index: 1; }

        /* --- 4. CAROUSEL & SERIES ARCHITECTURE --- */
        #dynamic-library { position: relative; z-index: 3; margin-top: -60px; padding-bottom: 50px; }
        .row-container { padding: 0 40px; margin-bottom: 25px; }
        .row-title { font-size: 1.1rem; margin-bottom: 5px; font-weight: bold; text-transform: capitalize; color: #e5e5e5; }
        .row-wrapper { position: relative; display: flex; align-items: center; }
        .row { display: flex; overflow-x: auto; overflow-y: hidden; gap: 10px; padding: 15px 0; scroll-behavior: smooth; scrollbar-width: none; flex-grow: 1; }
        .row::-webkit-scrollbar { display: none; }
        .slider-btn { position: absolute; background: transparent; color: rgba(255, 255, 255, 0.6); border: none; font-size: 2.5rem; cursor: pointer; z-index: 15; height: 100%; width: 40px; transition: color 0.2s, transform 0.2s; display: flex; align-items: center; justify-content: center; text-shadow: 2px 0px 8px rgba(0,0,0,0.9); }
        .slider-btn:hover { color: white; transform: scale(1.25); }
        .slider-btn.left { left: -25px; }
        .slider-btn.right { right: -25px; }
        
        .video-card { min-width: 200px; max-width: 200px; aspect-ratio: 16/9; background-color: #2f2f2f; border-radius: 4px; cursor: pointer; transition: transform 0.3s ease; position: relative; overflow: hidden; flex-shrink: 0; }
        .video-card img { width: 100%; height: 100%; object-fit: cover; display: block; }
        .video-card:hover { transform: scale(1.08); z-index: 10; box-shadow: 0px 4px 12px rgba(0,0,0,0.7); }
        .video-card:hover .play-icon { opacity: 1; }
        .play-icon { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); font-size: 2rem; color: white; opacity: 0; transition: opacity 0.3s; text-shadow: 0px 0px 10px rgba(0,0,0,0.8); z-index: 2; }
        .video-title { position: absolute; bottom: 0; width: 100%; padding: 8px 6px; background: linear-gradient(transparent, rgba(0,0,0,0.95)); text-align: center; font-weight: bold; font-size: 0.85rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; z-index: 2; }

        /* SERIES OVERLAY MODAL */
        #series-container { display: none; position: fixed; top: 0; left: 0; width: 100vw; height: 100dvh; background-color: #141414; z-index: 1500; overflow-y: auto; }
        .series-hero { position: relative; width: 100%; height: 45vh; background-size: cover; background-position: center; }
        .series-hero-overlay { position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: linear-gradient(to top, #141414 0%, rgba(20,20,20,0.2) 100%); }
        .series-back { position: absolute; top: 30px; left: 30px; background: rgba(20,20,20,0.8); color: white; border: 2px solid white; padding: 10px 20px; font-size: 1.1rem; font-weight: bold; cursor: pointer; border-radius: 4px; z-index: 10; transition: 0.2s; }
        .series-back:hover { background: white; color: black; }
        .series-title-huge { position: absolute; bottom: 20px; left: 40px; font-size: 4rem; text-shadow: 2px 2px 8px rgba(0,0,0,0.8); margin: 0; }
        .episodes-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 20px; padding: 0 40px 40px 40px; }
        .episodes-grid .video-card { min-width: 100%; max-width: 100%; }

        /* --- 5. MODERNIZED VIDEO PLAYER SCREEN --- */
        #player-container { display: none; position: fixed; top: 0; left: 0; width: 100vw; height: 100dvh; background-color: black; z-index: 99998; cursor: default; }
        #player-container:fullscreen, #player-container:-webkit-full-screen { width: 100vw; height: 100dvh; background-color: black; }
        
        #back-btn, #custom-controls, #audio-track-menu, #sub-track-menu, #resume-prompt { z-index: 2147483647 !important; isolation: isolate; will-change: opacity; }
        
        #back-btn { position: absolute; top: 30px; left: 30px; background: rgba(20,20,20,0.8); color: white; border: 2px solid rgba(255,255,255,0.2); padding: 10px 20px; font-size: 1.1rem; font-weight: bold; cursor: pointer; border-radius: 4px; transition: 0.3s ease; opacity: 1; box-shadow: 0 4px 10px rgba(0,0,0,0.8); }
        #back-btn:hover { background: white; color: black; }
        
        /* CRITICAL: Force video to absolute bottom layer without native controls */
        #video-player { position: absolute !important; top: 0; left: 0; width: 100%; height: 100%; object-fit: contain; z-index: 1; background-color: black; pointer-events: none; outline: none; aspect-ratio: 16/9; }

        /* NEW TWO-TIER CONTROL BAR LAYOUT */
        #custom-controls { position: absolute; bottom: 0; left: 0; right: 0; background: linear-gradient(to top, rgba(0,0,0,0.9) 0%, rgba(0,0,0,0.5) 60%, transparent 100%); display: flex; flex-direction: column; padding: 20px 30px 15px 30px; gap: 8px; opacity: 1; transition: opacity 0.3s ease; }
        .controls-progress { width: 100%; display: flex; align-items: center; }
        .controls-buttons { width: 100%; display: flex; justify-content: space-between; align-items: center; }
        .controls-left, .controls-right { display: flex; align-items: center; gap: 15px; }

        .ctrl-btn { background: transparent; border: none; color: #ffffff !important; cursor: pointer; padding: 5px; display: flex; align-items: center; justify-content: center; outline: none; }
        .ctrl-btn svg { width: 32px; height: 32px; fill: currentColor; transition: transform 0.2s cubic-bezier(0.4, 0, 0.2, 1), fill 0.2s; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.5)); }
        .ctrl-btn:hover svg { transform: scale(1.2); fill: #E50914; }
        
        #seek-bar { flex-grow: 1; cursor: pointer; accent-color: #E50914; height: 5px; width: 100%; margin: 0; }
        #volume-bar { width: 80px; cursor: pointer; accent-color: #E50914; height: 5px; }
        #time-display { font-size: 1rem; font-weight: 500; white-space: nowrap; font-variant-numeric: tabular-nums; text-shadow: 0 2px 4px rgba(0,0,0,0.9); letter-spacing: 0.5px; }

        /* Pop-up Menus for Audio and Subtitles */
        #audio-track-menu, #sub-track-menu { display: none; position: absolute; bottom: 90px; right: 60px; background: rgba(20,20,20,0.95); border: 1px solid #333; padding: 10px; border-radius: 8px; min-width: 250px; box-shadow: 0 10px 30px rgba(0,0,0,0.8); }
        #sub-track-menu { right: 110px; } /* Shift Subtitle menu over slightly */
        
        .audio-option { background: transparent; color: white; border: none; padding: 12px; width: 100%; text-align: left; cursor: pointer; border-bottom: 1px solid #333; font-size: 0.95rem; transition: background 0.2s; }
        .audio-option:last-child { border-bottom: none; }
        .audio-option:hover { background: rgba(229, 9, 20, 0.2); }
        .audio-option.active { color: #E50914; font-weight: bold; }

        /* Cinematic Full-Screen Resume Backdrop */
        #resume-prompt { display: none; position: absolute; top: 0; left: 0; width: 100vw; height: 100dvh; background-size: cover; background-position: center; }
        .resume-overlay { position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: linear-gradient(to right, rgba(0,0,0,0.95) 15%, rgba(0,0,0,0.3) 100%); display: flex; flex-direction: column; justify-content: center; align-items: flex-start; padding-left: 10%; }
        #resume-prompt h2 { margin-top: 0; margin-bottom: 10px; font-size: 3.5rem; text-shadow: 2px 2px 10px rgba(0,0,0,0.8); }
        .resume-subtitle { color: #ccc; font-size: 1.2rem; margin-bottom: 30px; }
        .resume-buttons-container { display: flex; gap: 15px; }
        .prompt-btn { background-color: white; color: black; font-weight: bold; border: none; border-radius: 4px; padding: 10px 25px; font-size: 1.1rem; cursor: pointer; display: flex; align-items: center; gap: 8px; transition: opacity 0.2s; box-shadow: 0 4px 10px rgba(0,0,0,0.6); }
        .prompt-btn.secondary { background-color: rgba(109, 109, 110, 0.7); color: white; }
        .prompt-btn:hover { opacity: 0.8; }

        /* --- ADAPTIVE RESPONSIVE ENGINE --- */
        @media (max-width: 600px) {
            .intro-logo { font-size: 3rem !important; }
            .hero { aspect-ratio: 3 / 4; max-height: none; padding: 0 20px !important; }
            .hero-title { font-size: 2rem !important; }
            .hero-description { font-size: 0.95rem !important; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
            .hero-content { max-width: 100%; }
            .row-container { padding: 0 20px !important; }
            .video-card { min-width: 40vw !important; max-width: 40vw !important; aspect-ratio: 16 / 9; }
            .slider-btn { display: none !important; } 
            
            .series-title-huge { font-size: 2.2rem; left: 20px; }
            .episodes-grid { padding: 0 20px 40px 20px; }

            #resume-prompt h2 { font-size: 2rem !important; }
            .resume-overlay { padding-left: 20px; align-items: center; text-align: center; }
            .resume-buttons-container { flex-direction: column; width: 100%; max-width: 250px; }
            
            #custom-controls { padding: 15px 15px 10px 15px; gap: 10px; }
            .controls-left { gap: 5px; }
            .controls-right { gap: 5px; }
            .ctrl-btn svg { width: 26px; height: 26px; }
            #volume-bar { display: none; } 
            #time-display { font-size: 0.85rem; }
            #audio-track-menu, #sub-track-menu { right: 10px !important; left: 10px !important; min-width: auto !important; bottom: 100px !important; }
        }
        @media (max-width: 900px) and (orientation: landscape) {
            .hero { aspect-ratio: 21 / 9; max-height: 100vh; padding: 0 30px !important; }
            .hero-title { font-size: 2rem !important; }
            .video-card { min-width: 25vw !important; max-width: 25vw !important; aspect-ratio: 16 / 9; }
            #custom-controls { padding: 10px 20px; gap: 8px; }
            .ctrl-btn svg { width: 24px; height: 24px; }
        }
        @media (min-width: 601px) and (max-width: 1024px) {
            .intro-logo { font-size: 4.5rem !important; }
            .hero { aspect-ratio: 16 / 9; max-height: 60vh; padding: 0 30px !important; }
            .hero-title { font-size: 2.5rem !important; }
            .hero-content { max-width: 70% !important; }
            .row-container { padding: 0 30px !important; }
            .video-card { min-width: 28vw !important; max-width: 28vw !important; aspect-ratio: 16 / 9; }
        }
        @media (min-width: 1921px) {
            .intro-logo { font-size: 8rem !important; }
            .hero { aspect-ratio: 21 / 9; max-height: 85vh; padding: 0 60px !important; }
            .hero-title { font-size: 5rem !important; }
            .hero-description { font-size: 1.6rem !important; }
            .row-container { padding: 0 60px !important; }
            .video-card { min-width: 15vw !important; max-width: 15vw !important; aspect-ratio: 16 / 9; }
            .ctrl-btn svg { width: 40px; height: 40px; }
        }
    </style>
</head>
<body>

    <div id="intro-animation">
        <video id="intro-bg-video" muted playsinline></video>
        <div class="intro-logo" id="logo-text">OTT Platform</div>
    </div>

    <div id="profile-selector">
        <h1 class="profile-heading">Who's watching?</h1>
        <div class="profile-list">
            <div class="profile-card" onclick="enterDashboard('I', 'p-blue', '🍿')">
                <div class="profile-avatar p-blue">🍿</div>
                <div class="profile-name">I</div>
            </div>
            <div class="profile-card" onclick="enterDashboard('Me', 'p-purple', '🏠')">
                <div class="profile-avatar p-purple">🏠</div>
                <div class="profile-name">Me</div>
            </div>
            <div class="profile-card" onclick="enterDashboard('Myself', 'p-yellow', '🧸')">
                <div class="profile-avatar p-yellow">🧸</div>
                <div class="profile-name">Myself</div>
            </div>
        </div>
    </div>

    <div id="browse-container">
        <nav id="navbar">
            <div class="logo">OTT</div>
            <div id="nav-filters" class="nav-filters-container"></div>
            
            <div class="nav-profile">
                <div id="nav-avatar-img" class="nav-avatar" style="display:flex; align-items:center; justify-content:center; font-size:1.2rem;"></div>
                <span id="current-user-name"></span>
            </div>
        </nav>

        <header class="hero">
            <div id="hero-backdrop-grid" class="hero-backdrop-grid"></div>
            <div class="hero-overlay"></div>
            <div class="hero-content">
                <h1 class="hero-title">My Personal Theater</h1>
                <p class="hero-description">Stream smoothly about my life moments and enjoy with me. This space is more than just a media gallery. It is a living collection of the defining chapters that make me who I am.</p>
                <button class="btn btn-play" id="hero-play-btn">▶ Play</button>
            </div>
            <div class="hero-fade-bottom"></div>
        </header>

        <div id="dynamic-library"></div>
    </div>

    <div id="series-container">
        <div class="series-hero" id="series-hero-banner">
            <div class="series-hero-overlay"></div>
            <button class="series-back" onclick="closeCollection()">← Back</button>
            <h1 class="series-title-huge" id="series-title">Collection Name</h1>
        </div>
        <div>
            <h2 style="margin: 30px 40px 20px 40px; color: #e5e5e5; font-size: 1.5rem;">Contents</h2>
            <div class="episodes-grid" id="episodes-list"></div>
        </div>
    </div>

    <div id="player-container">
        <button id="back-btn" onclick="closePlayer()">← Back</button>
        
        <div id="resume-prompt">
            <div class="resume-overlay">
                <h2 id="resume-title">Video Title</h2>
                <div class="resume-subtitle">Pick up right where you left off.</div>
                <div class="resume-buttons-container">
                    <button class="prompt-btn" onclick="startVideo(true)">▶ Resume</button>
                    <button class="prompt-btn secondary" onclick="startVideo(false)">↻ Play from Beginning</button>
                </div>
            </div>
        </div>

        <video id="video-player" playsinline></video>
        
        <div id="custom-controls">
            <div class="controls-progress">
                <input type="range" id="seek-bar" value="0" min="0" step="0.1">
            </div>
            
            <div class="controls-buttons">
                <div class="controls-left">
                    <button class="ctrl-btn" id="play-pause-btn" title="Play/Pause"></button>
                    <button class="ctrl-btn" id="rewind-btn" title="Rewind 10s">
                        <svg viewBox="0 0 24 24"><path d="M12 5V1L7 6l5 5V7c3.31 0 6 2.69 6 6s-2.69 6-6 6-6-2.69-6-6H4c0 4.42 3.58 8 8 8s8-3.58 8-8-3.58-8-8-8zm-1.1 11h-.85v-3.26l-1.01.31v-.69l1.77-.63h.09V16zm4.28-1.76c0 .32-.03.6-.1.82-.07.23-.17.42-.3.57-.13.15-.3.26-.51.33-.21.07-.46.11-.75.11-.3 0-.55-.04-.76-.11-.21-.07-.38-.18-.51-.33-.13-.15-.23-.34-.3-.57-.07-.22-.1-.5-.1-.82v-1.4c0-.32.03-.6.1-.82.07-.23.17-.42.3-.57.13-.15.3-.25.51-.32.21-.07.46-.11.76-.11.29 0 .54.04.75.11.21.07.38.17.51.32.13.15.23.34.3.57.07.22.1.5.1.82v1.4zm-.85-1.47c0-.28-.05-.49-.13-.64-.09-.15-.23-.23-.42-.23-.19 0-.34.08-.43.23-.08.15-.12.36-.12.64v1.54c0 .29.04.5.12.65.09.15.24.22.43.22.19 0 .33-.07.42-.22.08-.15.13-.36.13-.65v-1.54z"/></svg>
                    </button>
                    <button class="ctrl-btn" id="forward-btn" title="Forward 10s">
                        <svg viewBox="0 0 24 24"><path d="M18 13c0 3.31-2.69 6-6 6s-6-2.69-6-6 2.69-6 6-6v4l5-5-5-5v4c-4.42 0-8 3.58-8 8s3.58 8 8 8 8-3.58 8-8h-2zm-6.1 3h-.85v-3.26l-1.01.31v-.69l1.77-.63h.09V16zm4.28-1.76c0 .32-.03.6-.1.82-.07.23-.17.42-.3.57-.13.15-.3.26-.51.33-.21.07-.46.11-.75.11-.3 0-.55-.04-.76-.11-.21-.07-.38-.18-.51-.33-.13-.15-.23-.34-.3-.57-.07-.22-.1-.5-.1-.82v-1.4c0-.32.03-.6.1-.82.07-.23.17-.42.3-.57.13-.15.3-.25.51-.32.21-.07.46-.11.76-.11.29 0 .54.04.75.11.21.07.38.17.51.32.13.15.23.34.3.57.07.22.1.5.1.82v1.4zm-.85-1.47c0-.28-.05-.49-.13-.64-.09-.15-.23-.23-.42-.23-.19 0-.34.08-.43.23-.08.15-.12.36-.12.64v1.54c0 .29.04.5.12.65.09.15.24.22.43.22.19 0 .33-.07.42-.22.08-.15.13-.36.13-.65v-1.54z"/></svg>
                    </button>
                    <button class="ctrl-btn" id="mute-btn" title="Mute/Unmute"></button>
                    <input type="range" id="volume-bar" min="0" max="1" step="0.05" value="1">
                    <span id="time-display">0:00 / 0:00</span>
                </div>
                <div class="controls-right">
                    <button class="ctrl-btn" id="sub-track-btn" title="Subtitles">
                        <svg viewBox="0 0 24 24"><path d="M19 4H5c-1.11 0-2 .9-2 2v12c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm-8 7H9.5v-.5h-2v3h2V13H11v1c0 .55-.45 1-1 1H7c-.55 0-1-.45-1-1v-4c0-.55.45-1 1-1h3c.55 0 1 .45 1 1v1zm7 0h-1.5v-.5h-2v3h2V13H18v1c0 .55-.45 1-1 1h-3c-.55 0-1-.45-1-1v-4c0-.55.45-1 1-1h3c.55 0 1 .45 1 1v1z"/></svg>
                    </button>
                    <button class="ctrl-btn" id="audio-track-btn" title="Audio Tracks">
                        <svg viewBox="0 0 24 24"><path d="M12 3v9.28c-.47-.17-.97-.28-1.5-.28C8.01 12 6 14.01 6 16.5S8.01 21 10.5 21c2.31 0 4.2-1.75 4.45-4H15V6h4V3h-7z"/></svg>
                    </button>
                    <button class="ctrl-btn" id="fullscreen-btn" title="Fullscreen">
                        <svg viewBox="0 0 24 24"><path d="M7 14H5v5h5v-2H7v-3zm-2-4h2V7h3V5H5v5zm12 7h-3v2h5v-5h-2v3zM14 5v2h3v3h2V5h-5z"/></svg>
                    </button>
                </div>
            </div>
        </div>
        
        <div id="audio-track-menu"></div>
        <div id="sub-track-menu"></div>
    </div>

    <script>
        var fullLibrary = {};
        var flatVideoList = [];
        var audioHasPlayed = false;
        var transitionTriggered = false;
        var currentPlayingPath = '';
        var controlsTimeout;
        var isSeriesViewActive = false;

        // --- MODERN SVG ASSETS ---
        const svgPlay = `<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>`;
        const svgPause = `<svg viewBox="0 0 24 24"><path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/></svg>`;
        const svgVolOn = `<svg viewBox="0 0 24 24"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z"/></svg>`;
        const svgVolOff = `<svg viewBox="0 0 24 24"><path d="M16.5 12c0-1.77-1.02-3.29-2.5-4.03v2.21l2.45 2.45c.03-.2.05-.41.05-.63zm2.5 0c0 .94-.2 1.82-.54 2.64l1.51 1.51C20.63 14.91 21 13.5 21 12c0-4.28-2.99-7.86-7-8.77v2.06c2.89.86 5 3.54 5 6.71zM4.27 3L3 4.27 7.73 9H3v6h4l5 5v-6.73l4.25 4.25c-.67.52-1.42.93-2.25 1.18v2.06c1.38-.31 2.63-.95 3.69-1.81L19.73 21 21 19.73l-9-9L4.27 3zM12 4L9.91 6.09 12 8.18V4z"/></svg>`;
        const svgFolder = `<svg viewBox="0 0 24 24" style="width:40px;height:40px;fill:white;filter:drop-shadow(0px 2px 4px rgba(0,0,0,0.8));"><path d="M10 4H4c-1.1 0-1.99.9-1.99 2L2 18c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V8c0-1.1-.9-2-2-2h-8l-2-2z"/></svg>`;
        
        var launchSound = new Audio('/sound/launch.mp3');
        launchSound.volume = 1.0;

        function playAndFadeAudio() {
            if (audioHasPlayed) return;
            launchSound.play()
                .then(function() { 
                    audioHasPlayed = true; 
                    setTimeout(function() {
                        var fadeInterval = setInterval(function() {
                            if (launchSound.volume > 0.05) {
                                launchSound.volume -= 0.05;
                            } else {
                                launchSound.volume = 0;
                                launchSound.pause();
                                clearInterval(fadeInterval);
                            }
                        }, 50);
                    }, 2000);
                })
                .catch(function() { console.log("Autoplay stream pending validation."); });
        }

        window.addEventListener('DOMContentLoaded', function() {
            var bgVideo = document.getElementById('intro-bg-video');
            var logo = document.getElementById('logo-text');
            var player = document.getElementById('video-player');

            // --- CUSTOM CONTROLS JAVASCRIPT ---
            const playPauseBtn = document.getElementById('play-pause-btn');
            const rewindBtn = document.getElementById('rewind-btn');
            const forwardBtn = document.getElementById('forward-btn');
            const seekBar = document.getElementById('seek-bar');
            const muteBtn = document.getElementById('mute-btn');
            const volumeBar = document.getElementById('volume-bar');
            const timeDisplay = document.getElementById('time-display');
            const fsBtn = document.getElementById('fullscreen-btn');
            const playerContainer = document.getElementById('player-container');
            const customControls = document.getElementById('custom-controls');
            const backBtn = document.getElementById('back-btn');
            
            const audioMenu = document.getElementById('audio-track-menu');
            const audioTrackBtn = document.getElementById('audio-track-btn');
            const subMenu = document.getElementById('sub-track-menu');
            const subTrackBtn = document.getElementById('sub-track-btn');

            playPauseBtn.innerHTML = svgPlay;
            muteBtn.innerHTML = svgVolOn;

            // --- HARDENED INACTIVITY TIMER ---
            function showControls() {
                if (playerContainer.style.display === 'block') {
                    customControls.style.opacity = '1';
                    backBtn.style.opacity = '1';
                    playerContainer.style.cursor = 'default';
                    clearTimeout(controlsTimeout);
                    
                    controlsTimeout = setTimeout(() => {
                        if (!player.paused && document.getElementById('resume-prompt').style.display === 'none') {
                            customControls.style.opacity = '0';
                            backBtn.style.opacity = '0';
                            playerContainer.style.cursor = 'none';
                            audioMenu.style.display = 'none';
                            subMenu.style.display = 'none';
                        }
                    }, 3000);
                }
            }

            document.addEventListener('mousemove', showControls);
            playerContainer.addEventListener('mousemove', showControls);
            playerContainer.addEventListener('touchstart', showControls);
            
            playerContainer.addEventListener('dblclick', function(e) {
                if (!e.target.closest('#custom-controls') && !e.target.closest('#back-btn')) {
                    fsBtn.click();
                }
            });

            playerContainer.addEventListener('click', (e) => {
                showControls();
                if (!e.target.closest('#custom-controls') && !e.target.closest('#resume-prompt') && !e.target.closest('#back-btn')) {
                    if(player.paused) player.play(); else player.pause();
                }
            });

            playPauseBtn.onclick = function(e) {
                e.stopPropagation(); 
                if(player.paused) player.play(); else player.pause();
            };
            
            rewindBtn.onclick = function(e) {
                e.stopPropagation();
                player.currentTime = Math.max(0, player.currentTime - 10);
            };
            forwardBtn.onclick = function(e) {
                e.stopPropagation();
                player.currentTime = Math.min(player.duration, player.currentTime + 10);
            };
            
            player.addEventListener('play', () => { 
                playPauseBtn.innerHTML = svgPause; 
                showControls(); 
            });
            player.addEventListener('pause', () => { 
                playPauseBtn.innerHTML = svgPlay;
                showControls(); 
            });

            function formatTime(seconds) {
                if(isNaN(seconds)) return "0:00";
                let m = Math.floor(seconds / 60);
                let s = Math.floor(seconds % 60);
                return m + ":" + (s < 10 ? "0" + s : s);
            }

            player.addEventListener('timeupdate', function() {
                seekBar.value = player.currentTime;
                seekBar.max = player.duration || 100;
                timeDisplay.innerText = formatTime(player.currentTime) + " / " + formatTime(player.duration);
                
                if (player.currentTime > 0 && currentPlayingPath !== '') {
                    localStorage.setItem('progress_' + currentPlayingPath, player.currentTime);
                }
            });

            seekBar.addEventListener('input', function(e) {
                e.stopPropagation();
                player.currentTime = seekBar.value;
            });

            muteBtn.onclick = function(e) {
                e.stopPropagation();
                player.muted = !player.muted;
                muteBtn.innerHTML = player.muted ? svgVolOff : svgVolOn;
            };

            volumeBar.addEventListener('input', function(e) {
                e.stopPropagation();
                player.volume = volumeBar.value;
                player.muted = volumeBar.value == 0;
                muteBtn.innerHTML = player.muted ? svgVolOff : svgVolOn;
            });

            fsBtn.onclick = function(e) {
                e.stopPropagation();
                if (!document.fullscreenElement && !document.webkitFullscreenElement) {
                    if (playerContainer.requestFullscreen) {
                        playerContainer.requestFullscreen().catch(err => { console.log(err) });
                    } else if (playerContainer.webkitRequestFullscreen) {
                        playerContainer.webkitRequestFullscreen();
                    }
                } else {
                    if (document.exitFullscreen) {
                        document.exitFullscreen();
                    } else if (document.webkitExitFullscreen) {
                        document.webkitExitFullscreen();
                    }
                }
            };

            // --- AUDIO AND SUBTITLE TRACK PROCESSING ---
            player.addEventListener('loadedmetadata', function() {
                
                // 1. Audio Track Extraction
                audioMenu.innerHTML = '';
                if (player.audioTracks && player.audioTracks.length > 0) {
                    for (let i = 0; i < player.audioTracks.length; i++) {
                        const track = player.audioTracks[i];
                        const btn = document.createElement('button');
                        btn.className = 'audio-option' + (track.enabled ? ' active' : '');
                        btn.innerText = track.language || track.label || 'Track ' + (i + 1);
                        
                        btn.onclick = function(e) {
                            e.stopPropagation();
                            for (let j = 0; j < player.audioTracks.length; j++) {
                                player.audioTracks[j].enabled = (i === j);
                            }
                            Array.from(audioMenu.children).forEach(c => c.classList.remove('active'));
                            btn.classList.add('active');
                            audioMenu.style.display = 'none';
                        };
                        audioMenu.appendChild(btn);
                    }
                } else if (!player.audioTracks || player.duration > 0) {
                    audioMenu.innerHTML = '<div class="audio-option" style="font-size: 0.85rem; color: #aaa; cursor: default; line-height:1.4;"><b>Playback Note:</b><br><br>No embedded MP4 audio tracks found.</div>';
                }

                // 2. Subtitle Track Extraction
                subMenu.innerHTML = '';
                if (player.textTracks && player.textTracks.length > 0) {
                    
                    // Create an "Off" button for Subtitles
                    const offBtn = document.createElement('button');
                    offBtn.className = 'audio-option active';
                    offBtn.innerText = 'Subtitles Off';
                    offBtn.onclick = function(e) {
                        e.stopPropagation();
                        for(let j=0; j < player.textTracks.length; j++) {
                            player.textTracks[j].mode = 'disabled';
                        }
                        Array.from(subMenu.children).forEach(c => c.classList.remove('active'));
                        offBtn.classList.add('active');
                        subMenu.style.display = 'none';
                    };
                    subMenu.appendChild(offBtn);

                    // Add dynamic embedded tracks
                    for (let i = 0; i < player.textTracks.length; i++) {
                        const track = player.textTracks[i];
                        
                        // Check if browser turned a track on by default
                        const isActive = track.mode === 'showing';
                        if (isActive) offBtn.classList.remove('active');
                        else track.mode = 'disabled'; // Ensure non-active ones are fully off

                        const btn = document.createElement('button');
                        btn.className = 'audio-option' + (isActive ? ' active' : '');
                        btn.innerText = track.language || track.label || 'Subtitle Track ' + (i + 1);
                        
                        btn.onclick = function(e) {
                            e.stopPropagation();
                            for (let j = 0; j < player.textTracks.length; j++) {
                                player.textTracks[j].mode = (i === j) ? 'showing' : 'disabled';
                            }
                            Array.from(subMenu.children).forEach(c => c.classList.remove('active'));
                            btn.classList.add('active');
                            subMenu.style.display = 'none';
                        };
                        subMenu.appendChild(btn);
                    }
                } else {
                    subMenu.innerHTML = '<div class="audio-option" style="font-size: 0.85rem; color: #aaa; cursor: default; line-height:1.4;">No embedded Web-friendly subtitles (mov_text) found.</div>';
                }
            });
            
            // UI Toggle Logic ensures menus don't overlap
            audioTrackBtn.onclick = function(e) {
                e.stopPropagation();
                audioMenu.style.display = audioMenu.style.display === 'none' ? 'block' : 'none';
                subMenu.style.display = 'none';
            };

            subTrackBtn.onclick = function(e) {
                e.stopPropagation();
                subMenu.style.display = subMenu.style.display === 'none' ? 'block' : 'none';
                audioMenu.style.display = 'none';
            };

            if (bgVideo) {
                bgVideo.src = '/launch/video.mp4';
                bgVideo.load();
                bgVideo.addEventListener('loadedmetadata', function() {
                    bgVideo.currentTime = Math.max(0, bgVideo.duration - 2);
                });
                bgVideo.addEventListener('ended', triggerPageTransition);
                bgVideo.addEventListener('error', function() { triggerPageTransition(); });
            }

            if (logo) logo.classList.add('play-animation');
            playAndFadeAudio();

            setTimeout(function() {
                if (bgVideo) {
                    bgVideo.style.opacity = '1';
                    bgVideo.play().catch(function() { triggerPageTransition(); });
                } else {
                    triggerPageTransition();
                }
            }, 2500);

            setupCustomBackdropCollage();
        });

        function triggerPageTransition() {
            if (transitionTriggered) return;
            transitionTriggered = true;

            var intro = document.getElementById('intro-animation');
            if (intro) {
                intro.style.transition = 'opacity 0.6s ease';
                intro.style.opacity = '0';
                setTimeout(function() {
                    intro.style.display = 'none';
                    var selector = document.getElementById('profile-selector');
                    if (selector) selector.style.display = 'flex';
                }, 600);
            }
        }

        var gestureCatcher = function() {
            playAndFadeAudio();
            window.removeEventListener('click', gestureCatcher);
            window.removeEventListener('keydown', gestureCatcher);
        };
        window.addEventListener('click', gestureCatcher);
        window.addEventListener('keydown', gestureCatcher);

        function setupCustomBackdropCollage() {
            fetch('/api/backdrops')
                .then(res => res.json())
                .then(images => {
                    const gridContainer = document.getElementById('hero-backdrop-grid');
                    if (!gridContainer) return;
                    if (images && images.length > 0) {
                        gridContainer.innerHTML = "";
                        for (let i = 0; i < 24; i++) {
                            const imgFile = images[i % images.length];
                            const imgTag = document.createElement('img');
                            imgTag.src = '/backdrop/' + encodeURIComponent(imgFile);
                            gridContainer.appendChild(imgTag);
                        }
                    } else {
                        gridContainer.innerHTML = '<img src="https://images.unsplash.com/photo-1626814026160-2237a95fc5a0?q=80&w=2070&auto=format&fit=crop" style="grid-column: 1 / -1; width: 100%; height: 100%; object-fit: cover;">';
                    }
                }).catch(err => console.log("Backdrop exception handled safely."));
        }

        function enterDashboard(name, avatarClass, emoji) {
            const selector = document.getElementById('profile-selector');
            if (selector) selector.style.opacity = '0';
            setTimeout(function() {
                if (selector) selector.style.display = 'none';
                
                document.getElementById('current-user-name').innerText = name;
                var navAvatar = document.getElementById('nav-avatar-img');
                navAvatar.className = 'nav-avatar ' + avatarClass;
                navAvatar.innerText = emoji;

                document.getElementById('browse-container').style.display = 'block';
                loadLibrary();
            }, 500);
        }

        window.addEventListener('scroll', () => {
            const nav = document.getElementById('navbar');
            if (window.scrollY > 50) nav.classList.add('scrolled');
            else nav.classList.remove('scrolled');
        });

        // =========================================================================
        // HIERARCHY FRONTEND PARSER (Supports Level 1 Main Cats -> Level 2 Rows)
        // =========================================================================

        function loadLibrary() {
            fetch('/api/videos')
                .then(response => response.json())
                .then(data => {
                    fullLibrary = data;
                    flatVideoList = [];
                    
                    // Build Flat List for the Hero Play Button
                    for (const mainCat of Object.values(fullLibrary)) {
                        for (const subCat of Object.values(mainCat)) {
                            subCat.forEach(item => {
                                if (item.isCollection) {
                                    item.videos.forEach(v => flatVideoList.push(v));
                                } else {
                                    flatVideoList.push(item);
                                }
                            });
                        }
                    }
                    
                    populateFilters();
                    renderDashboard('All');
                });
        }

        function populateFilters() {
            const filterContainer = document.getElementById('nav-filters');
            filterContainer.innerHTML = `<span class="filter-opt active" onclick="filterCategory('All')">Home</span>`;
            
            // Generate Filters based on Level 1 Main Folders
            Object.keys(fullLibrary).forEach(cat => {
                filterContainer.innerHTML += `<span class="filter-opt" onclick="filterCategory('${cat}')">${cat}</span>`;
            });
        }

        window.filterCategory = function(cat) {
            const opts = document.querySelectorAll('.filter-opt');
            opts.forEach(opt => opt.classList.remove('active'));
            event.target.classList.add('active');
            renderDashboard(cat);
        };

        function renderDashboard(filter) {
            const libraryContainer = document.getElementById('dynamic-library');
            libraryContainer.innerHTML = ""; 
            
            let rowIdCounter = 0;
            let renderedAnything = false;

            // Iterate over Level 1 (Main Categories / Navigation Filters)
            for (const [mainCategory, subCategories] of Object.entries(fullLibrary)) {
                if (filter !== 'All' && mainCategory !== filter) continue;
                
                // Iterate over Level 2 (Sub Categories / Dashboard Rows)
                for (const [subCategoryName, items] of Object.entries(subCategories)) {
                    if (items.length === 0) continue;
                    
                    renderedAnything = true;
                    rowIdCounter++;
                    const rowId = 'row-' + rowIdCounter;
                    
                    // Clean up row title if it's an uncategorized top-level video
                    const displayTitle = subCategoryName === 'Uncategorized' ? mainCategory : subCategoryName;
                    
                    let rowHtml = `
                        <div class="row-container">
                            <h2 class="row-title">${displayTitle}</h2>
                            <div class="row-wrapper">
                                <button class="slider-btn left" onclick="slide('${rowId}', -240)">&#10094;</button>
                                <div class="row" id="${rowId}">
                    `;

                    // Render Level 3 Items (Videos or Collections)
                    items.forEach(item => {
                        const cleanTitle = item.name.replace(/\.(mp4|mkv)$/i, '');
                        const thumbUrl = '/api/thumbnails/' + encodeURIComponent(item.path);
                        
                        if (item.isCollection) {
                            const safeItem = encodeURIComponent(JSON.stringify(item));
                            rowHtml += `
                                <div class="video-card" onclick="openCollection('${safeItem}')">
                                    <img src="${thumbUrl}" alt="${cleanTitle}" loading="lazy">
                                    <div class="play-icon">${svgFolder}</div>
                                    <div class="video-title" title="${cleanTitle}">${cleanTitle}</div>
                                </div>
                            `;
                        } else {
                            const safePath = item.path.replace(/'/g, "\\'");
                            const safeTitle = cleanTitle.replace(/'/g, "\\'");
                            rowHtml += `
                                <div class="video-card" onclick="playVideo('${safePath}', '${safeTitle}')">
                                    <img src="${thumbUrl}" alt="${cleanTitle}" loading="lazy">
                                    <div class="play-icon">${svgPlay}</div>
                                    <div class="video-title" title="${cleanTitle}">${cleanTitle}</div>
                                </div>
                            `;
                        }
                    });

                    rowHtml += `
                                </div>
                                <button class="slider-btn right" onclick="slide('${rowId}', 240)">&#10095;</button>
                            </div>
                        </div>
                    `;
                    libraryContainer.innerHTML += rowHtml;
                }
            }

            if (!renderedAnything) {
                libraryContainer.innerHTML = "<h2 style='padding: 0 40px;'>No folders or files found inside /videos.</h2>";
            }
        }

        document.getElementById('hero-play-btn').onclick = () => {
            if (flatVideoList.length === 0) return;
            const lastPlayedPath = localStorage.getItem('recentlyPlayed');
            let targetVideo = flatVideoList[0];
            
            if (lastPlayedPath) {
                const found = flatVideoList.find(v => v.path === lastPlayedPath);
                if (found) targetVideo = found;
            }
            
            const cleanTitle = targetVideo.name.replace(/\.(mp4|mkv)$/i, '');
            playVideo(targetVideo.path, cleanTitle);
        };

        function slide(rowId, amount) {
            document.getElementById(rowId).scrollBy({ left: amount, behavior: 'smooth' }); 
        }

        // --- THE OVERLAY LOGIC FOR COLLECTIONS/SERIES ---
        window.openCollection = function(encodedItem) {
            const item = JSON.parse(decodeURIComponent(encodedItem));
            
            document.getElementById('browse-container').style.display = 'none';
            document.getElementById('series-container').style.display = 'block';
            window.scrollTo(0,0);
            
            const thumbUrl = '/api/thumbnails/' + encodeURIComponent(item.path);
            document.getElementById('series-hero-banner').style.backgroundImage = 'url("' + thumbUrl + '")';
            document.getElementById('series-title').innerText = item.name;
            
            const epsContainer = document.getElementById('episodes-list');
            epsContainer.innerHTML = '';
            
            item.videos.forEach(vid => {
                let cleanTitle = vid.name.replace(/\.(mp4|mkv)$/i, '');
                
                if (vid.isEpisode) {
                    const epMatch = cleanTitle.match(/(episode\s*\d+)/i);
                    if (epMatch) {
                        cleanTitle = epMatch[1].charAt(0).toUpperCase() + epMatch[1].slice(1).toLowerCase();
                    }
                }

                const vidThumbUrl = '/api/thumbnails/' + encodeURIComponent(vid.path);
                const safePath = vid.path.replace(/'/g, "\\'");
                const safeTitle = cleanTitle.replace(/'/g, "\\'");
                
                epsContainer.innerHTML += `
                    <div class="video-card" onclick="playVideo('${safePath}', '${safeTitle}')">
                        <img src="${vidThumbUrl}" alt="${cleanTitle}" loading="lazy">
                        <div class="play-icon">${svgPlay}</div>
                        <div class="video-title" title="${cleanTitle}">${cleanTitle}</div>
                    </div>
                `;
            });
        };

        window.closeCollection = function() {
            document.getElementById('series-container').style.display = 'none';
            document.getElementById('browse-container').style.display = 'block';
        };

        window.playVideo = function(filepath, title) {
            localStorage.setItem('recentlyPlayed', filepath);
            currentPlayingPath = filepath;
            
            document.body.style.overflow = 'hidden';
            
            const playerContainer = document.getElementById('player-container');
            const player = document.getElementById('video-player');
            const resumePrompt = document.getElementById('resume-prompt');
            const audioMenu = document.getElementById('audio-track-menu');
            const subMenu = document.getElementById('sub-track-menu');
            
            audioMenu.style.display = 'none';
            subMenu.style.display = 'none';
            playerContainer.style.display = 'block';
            player.src = '/api/videos/' + encodeURIComponent(filepath);
            
            const thumbUrl = '/api/thumbnails/' + encodeURIComponent(filepath);
            resumePrompt.style.backgroundImage = 'url("' + thumbUrl + '")';
            document.getElementById('resume-title').innerText = title || 'Continue Watching';
            
            const savedTime = localStorage.getItem('progress_' + filepath);
            if (savedTime && parseFloat(savedTime) > 0) {
                resumePrompt.style.display = 'block';
            } else {
                resumePrompt.style.display = 'none';
                player.play();
            }
        };

        window.startVideo = function(resumePlayback) {
            const player = document.getElementById('video-player');
            document.getElementById('resume-prompt').style.display = 'none';
            
            if (resumePlayback) {
                const savedTime = localStorage.getItem('progress_' + currentPlayingPath);
                if (savedTime) player.currentTime = parseFloat(savedTime);
            } else {
                player.currentTime = 0;
            }
            player.play();
        };

        window.closePlayer = function() {
            if (document.fullscreenElement || document.webkitFullscreenElement) {
                if (document.exitFullscreen) {
                    document.exitFullscreen().catch(err => console.log(err));
                } else if (document.webkitExitFullscreen) {
                    document.webkitExitFullscreen();
                }
            }
            
            document.body.style.overflow = 'auto';
            
            document.getElementById('player-container').style.display = 'none';
            document.getElementById('resume-prompt').style.display = 'none';
            document.getElementById('audio-track-menu').style.display = 'none';
            document.getElementById('sub-track-menu').style.display = 'none';
            
            const player = document.getElementById('video-player');
            player.pause();
            player.src = '';
            currentPlayingPath = '';
            clearTimeout(controlsTimeout);
        };
    </script>
</body>
</html>
"""

# ============================================================================
# ========================== BACKEND: SERVER LOGIC ===========================
# ============================================================================

@app.route('/')
def index():
    return render_template_string(FRONTEND_HTML.replace('/*BACKDROP_OPACITY_PLACEHOLDER*/', str(BACKDROP_OPACITY)))

@app.route('/launch/video.mp4')
def serve_launch_video():
    filename = 'launch.mp4'
    if os.path.exists(os.path.join(LAUNCH_DIR, filename)):
        return send_from_directory(os.path.abspath(LAUNCH_DIR), filename, conditional=True)
    return "launch.mp4 not found inside launch directory folder", 404

@app.route('/sound/launch.mp3')
def serve_launch_sound():
    if os.path.exists(SOUND_DIR):
        mp3_files = [f for f in os.listdir(SOUND_DIR) if f.lower().endswith('.mp3')]
        if mp3_files:
            return send_from_directory(os.path.abspath(SOUND_DIR), mp3_files[0], mimetype='audio/mpeg', conditional=True)
    return "No audio tracks discovered inside sound path directory", 404

@app.route('/api/backdrops')
def get_backdrops():
    if not os.path.exists(BACKDROP_DIR):
        return jsonify([])
    valid_exts = ('.jpg', '.jpeg', '.png', '.webp')
    images = [f for f in os.listdir(BACKDROP_DIR) if f.lower().endswith(valid_exts)]
    return jsonify(images)

@app.route('/backdrop/<path:filename>')
def serve_backdrop(filename):
    return send_from_directory(os.path.abspath(BACKDROP_DIR), filename)

@app.route('/api/videos')
def get_videos():
    library = {}
    
    # Iterate through Level 1 (Main Folders inside 'videos')
    for main_cat in sorted(os.listdir(VIDEO_DIR)):
        main_path = os.path.join(VIDEO_DIR, main_cat)
        
        # --- LEVEL 1: MAIN CATEGORIES (Nav Filters) ---
        if os.path.isdir(main_path):
            library[main_cat] = {}
            
            for sub_cat in sorted(os.listdir(main_path)):
                sub_path = os.path.join(main_path, sub_cat)
                
                # --- LEVEL 2: STANDALONE VIDEOS IN LEVEL 1 ---
                if os.path.isfile(sub_path) and sub_cat.lower().endswith(('.mp4', '.mkv')):
                    if "Uncategorized" not in library[main_cat]:
                        library[main_cat]["Uncategorized"] = []
                    library[main_cat]["Uncategorized"].append({
                        "isCollection": False,
                        "name": sub_cat,
                        "path": f"{main_cat}/{sub_cat}"
                    })
                    
                # --- LEVEL 2: SUBFOLDERS (Dashboard Rows) ---
                elif os.path.isdir(sub_path):
                    library[main_cat][sub_cat] = []
                    
                    for item in sorted(os.listdir(sub_path)):
                        item_path = os.path.join(sub_path, item)
                        
                        # --- LEVEL 3: VIDEOS INSIDE SUBFOLDERS ---
                        if os.path.isfile(item_path) and item.lower().endswith(('.mp4', '.mkv')):
                            library[main_cat][sub_cat].append({
                                "isCollection": False,
                                "name": item,
                                "path": f"{main_cat}/{sub_cat}/{item}"
                            })
                            
                        # --- LEVEL 3: SERIES/COLLECTION FOLDERS ---
                        elif os.path.isdir(item_path):
                            episodes = []
                            for ep_item in sorted(os.listdir(item_path)):
                                ep_path = os.path.join(item_path, ep_item)
                                if os.path.isfile(ep_path) and ep_item.lower().endswith(('.mp4', '.mkv')):
                                    # Flag as episode ONLY if "episode" is in the title
                                    is_episode = 'episode' in ep_item.lower()
                                    episodes.append({
                                        "name": ep_item,
                                        "path": f"{main_cat}/{sub_cat}/{item}/{ep_item}",
                                        "isEpisode": is_episode
                                    })
                            
                            # Build the Collection if videos were found inside
                            if episodes:
                                library[main_cat][sub_cat].append({
                                    "isCollection": True,
                                    "name": item,
                                    "path": f"{main_cat}/{sub_cat}/{item}",
                                    "videos": episodes
                                })
            
            # Clean up empty subcategories
            library[main_cat] = {k: v for k, v in library[main_cat].items() if v}
            
    # Clean up empty main categories
    library = {k: v for k, v in library.items() if v}
            
    return jsonify(library)

@app.route('/api/thumbnails/<path:filepath>')
def get_thumbnail(filepath):
    target_path = os.path.join(VIDEO_DIR, filepath)
    parent_dir = os.path.dirname(target_path)
    possible_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.JPG', '.JPEG', '.PNG', '.WEBP']
    
    # Strictly define base_name whether it is a folder or file
    if os.path.isdir(target_path):
        base_name = os.path.basename(target_path)
    else:
        base_name = os.path.splitext(os.path.basename(target_path))[0]
        
    # ==============================================================
    # 1. STRICT "SAME NAME" RULE: Check parent directory for <Name>.ext
    # ==============================================================
    for ext in possible_extensions:
        img_path = os.path.join(parent_dir, base_name + ext)
        if os.path.exists(img_path): return send_file(img_path)
        
    # ==============================================================
    # 2. FOR DIRECTORIES (Series Folders): Also check inside the folder
    # ==============================================================
    if os.path.isdir(target_path):
        for ext in possible_extensions:
            img_path = os.path.join(target_path, base_name + ext)
            if os.path.exists(img_path): return send_file(img_path)
            
            # Fallback to poster inside series folder
            img_path_poster = os.path.join(target_path, 'poster' + ext)
            if os.path.exists(img_path_poster): return send_file(img_path_poster)
            
        # If no image found for the series, try to grab the first episode's frame
        first_ep = None
        for f in sorted(os.listdir(target_path)):
            if f.lower().endswith(('.mp4', '.mkv')):
                first_ep = os.path.join(target_path, f)
                break
        
        if first_ep:
            target_path = first_ep  
        else:
            return "No video found in series", 404
            
    # ==============================================================
    # 3. FALLBACK: OPENCV AUTOMATED THUMBNAIL (For videos without images)
    # ==============================================================
    safe_thumb_name = filepath.replace('/', '_').replace('\\', '_') + '.jpg'
    thumb_path = os.path.join(THUMB_DIR, safe_thumb_name)
    
    if not os.path.exists(thumb_path) and os.path.exists(target_path) and os.path.isfile(target_path):
        try:
            cap = cv2.VideoCapture(target_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            target_frame = int(fps * 1) if fps > 0 else 30 
            cap.set(cv2.CAP_PROP_POS_FRAMES, target_frame)
            
            ret, frame = cap.read()
            if ret:
                cv2.imwrite(thumb_path, frame)
            cap.release()
        except Exception:
            pass

    if os.path.exists(thumb_path):
        return send_file(thumb_path, mimetype='image/jpeg')
        
    return "Thumbnail not generated", 404

@app.route('/api/videos/<path:filepath>')
def stream_video(filepath):
    # FORCE MKV FILES TO BE READ AS MP4
    if filepath.lower().endswith('.mkv'):
        return send_from_directory(os.path.abspath(VIDEO_DIR), filepath, conditional=True, mimetype='video/mp4')
    
    return send_from_directory(os.path.abspath(VIDEO_DIR), filepath, conditional=True)

if __name__ == '__main__':
    local_ip = get_local_ip()
    print(f"\n=========================================================")
    print(f"Local OTT is Live and Broadcasted!")
    print(f"=========================================================")
    print(f"  --> Local Machine:  http://localhost:****")
    print(f"  --> On Your Wi-Fi:  http://{local_ip}:****")
    print(f"=========================================================\n")
    
    app.run(host='0.0.0.0', port=3000, debug=True)
