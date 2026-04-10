import re

with open("index_2.html", "r") as f:
    content = f.read()

# 1. Favicon: Logo_cropped.png -> Logo.png
content = content.replace('href="Logo_cropped.png"', 'href="Logo.png"')
content = content.replace('src="Logo_cropped.png"', 'src="Logo.png"')

# 2. Add Background Video
if '<video autoplay loop muted' not in content:
    body_tag_index = content.find("<body>")
    if body_tag_index != -1:
        insert_idx = body_tag_index + len("<body>\n")
        bg_video_html = '    <video autoplay loop muted playsinline id="bg-video">\n        <source src="335040_medium.mp4" type="video/mp4">\n    </video>\n'
        content = content[:insert_idx] + bg_video_html + content[insert_idx:]

# 3. Completely replace <style> block
style_start = content.find("<style>")
style_end = content.find("</style>") + len("</style>")

if style_start != -1 and style_end != -1:
    new_css = """<style>
        :root {
            /* Agri-Nature Glassmorphic Theme */
            --glass-bg: rgba(10, 20, 10, 0.4);
            --glass-border: rgba(255, 255, 255, 0.15);
            --accent-primary: #10b981; /* Emerald Green */
            --accent-gradient: linear-gradient(135deg, #10b981, #059669);
            --text-main: #ffffff;
            --text-muted: rgba(255, 255, 255, 0.7);
        }

        * { margin: 0; padding: 0; box-sizing: border-box; font-family: "Outfit", sans-serif; letter-spacing: 0.3px; }

        body {
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            color: var(--text-main);
            overflow: hidden;
            background: #000;
        }

        #bg-video {
            position: fixed; top: 0; left: 0;
            width: 100vw; height: 100vh;
            object-fit: cover;
            z-index: -1;
            filter: brightness(0.55) saturate(1.2);
            transition: filter 0.5s ease;
        }

        .glass-container {
            width: 95vw;
            max-width: 1200px;
            height: 90vh;
            background: var(--glass-bg);
            backdrop-filter: blur(24px) saturate(150%);
            -webkit-backdrop-filter: blur(24px) saturate(150%);
            border: 1px solid var(--glass-border);
            border-radius: 24px;
            display: flex;
            flex-direction: column;
            position: relative;
            box-shadow: 0 30px 80px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.3);
            overflow: hidden;
            z-index: 10;
        }

        /* --- Top Navigation --- */
        .top-nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 20px 48px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            background: rgba(0, 0, 0, 0.2);
            z-index: 30;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 16px;
        }

        #logo {
            height: 55px;
            object-fit: contain;
            animation: breatheLogo 4s infinite alternate ease-in-out;
            border-radius: 50%;
        }

        @keyframes breatheLogo {
            0% { transform: scale(1); filter: drop-shadow(0 0 5px rgba(16, 185, 129, 0.4)); }
            100% { transform: scale(1.08); filter: drop-shadow(0 0 20px rgba(16, 185, 129, 0.8)); }
        }

        .brand h1 {
            font-size: 24px;
            font-weight: 500;
            color: #fff;
            text-transform: uppercase;
            text-shadow: 0 2px 10px rgba(0,0,0,0.5);
        }

        /* --- Language Select --- */
        #language-select { position: relative; }
        #lang-btn {
            background: rgba(255, 255, 255, 0.08);
            color: var(--text-main);
            border: 1px solid rgba(255, 255, 255, 0.2);
            padding: 10px 24px;
            border-radius: 50px;
            cursor: pointer;
            font-size: 0.95rem;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            backdrop-filter: blur(10px);
        }
        #lang-btn:hover { 
            background: rgba(255, 255, 255, 0.2); 
            border-color: #fff; 
            box-shadow: 0 0 20px rgba(255,255,255,0.2);
            transform: translateY(-2px);
        }
        
        #lang-options {
            display: none;
            position: absolute;
            top: calc(100% + 10px);
            right: 0;
            width: 150px;
            background: rgba(10, 15, 10, 0.9);
            backdrop-filter: blur(30px);
            border-radius: 12px;
            border: 1px solid var(--glass-border);
            list-style: none;
            overflow: hidden;
            box-shadow: 0 15px 40px rgba(0,0,0,0.8);
            z-index: 100;
        }
        #lang-options li {
            padding: 14px 20px;
            cursor: pointer;
            font-size: 0.95rem;
            color: var(--text-muted);
            border-bottom: 1px solid rgba(255,255,255,0.05);
            text-align: right;
            transition: all 0.2s;
        }
        #lang-options li:hover { background: rgba(16, 185, 129, 0.2); color: #fff; padding-right: 25px; }

        /* --- Main Chat Area --- */
        #chat-container {
            flex: 1;
            display: flex;
            flex-direction: column;
            padding: 40px 60px;
            padding-bottom: 140px;
            overflow-y: auto;
            scroll-behavior: smooth;
        }
        #chat-container::-webkit-scrollbar { width: 6px; }
        #chat-container::-webkit-scrollbar-thumb { background: rgba(255, 255, 255, 0.2); border-radius: 10px; }

        #greeting-container {
            display: flex;
            align-items: center;
            justify-content: center;
            height: 100%;
            transition: opacity 0.6s ease;
        }
        #greeting {
            font-size: 2.6rem;
            font-weight: 300;
            color: #fff;
            text-align: center;
            line-height: 1.4;
            text-shadow: 0 4px 30px rgba(0,0,0,0.8);
        }
        .fade-out { opacity: 0; }

        .chat { display: flex; flex-direction: column; gap: 30px; padding-top: 10px;}

        .message {
            max-width: 75%;
            padding: 22px 28px;
            border-radius: 20px;
            font-size: 1.05rem;
            line-height: 1.7;
            font-weight: 300;
            white-space: pre-wrap;
            animation: slideUp 0.5s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
            position: relative;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            backdrop-filter: blur(10px);
        }

        @keyframes slideUp {
            0% { opacity: 0; transform: translateY(20px); }
            100% { opacity: 1; transform: translateY(0); }
        }

        .message.bot {
            align-self: flex-start;
            background: rgba(10, 10, 10, 0.6);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-top-left-radius: 4px;
            color: #f8fafc;
        }

        .message.user {
            align-self: flex-end;
            background: var(--accent-gradient);
            border: 1px solid rgba(255, 255, 255, 0.3);
            border-bottom-right-radius: 4px;
            color: #fff;
            box-shadow: 0 10px 30px rgba(16, 185, 129, 0.4);
        }

        /* --- Markdown Elements --- */
        .message strong { font-weight: 600; color: #fff; }
        .message ul, .message ol { margin-left: 20px; margin-top: 12px; margin-bottom: 12px; }
        .message li { margin-bottom: 8px; }
        .message p { margin-bottom: 12px; }
        .message h1, .message h2, .message h3 { font-weight: 500; margin-bottom: 12px; margin-top: 20px; border-bottom: 1px solid rgba(255,255,255,0.15); padding-bottom: 6px; }

        .user-image-container img {
            max-width: 100%;
            height: auto;
            border-radius: 12px;
            display: block;
            margin-top: 8px;
        }

        /* --- Audio Button --- */
        .speak-btn {
            position: absolute;
            bottom: 12px;
            right: 16px;
            background: rgba(255,255,255,0.1);
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 50%;
            width: 36px; height: 36px;
            cursor: pointer;
            color: #fff;
            display: flex; justify-content: center; align-items: center;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            opacity: 0.5;
        }
        .message.bot:hover .speak-btn { opacity: 0.9; }
        .speak-btn:hover { 
            background: #fff; 
            color: #0f172a;
            transform: scale(1.15) translateY(-2px);
            box-shadow: 0 4px 15px rgba(255,255,255,0.4);
            opacity: 1 !important;
        }
        .speak-btn svg { width: 16px; height: 16px; }
        .speak-btn.playing { background: var(--accent-primary); color: #fff; border-color: transparent; box-shadow: 0 0 20px rgba(16,185,129,0.6); }

        /* --- Input Dock --- */
        #input-container {
            position: absolute;
            bottom: 40px;
            left: 50%;
            transform: translateX(-50%);
            width: 85%;
            max-width: 900px;
            background: rgba(0, 0, 0, 0.5);
            border: 1px solid rgba(255, 255, 255, 0.2);
            padding: 12px 20px;
            border-radius: 50px;
            display: flex;
            align-items: center;
            gap: 16px;
            box-shadow: 0 20px 50px rgba(0,0,0,0.6), inset 0 2px 10px rgba(255,255,255,0.1);
            backdrop-filter: blur(40px);
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        }
        #input-container:focus-within { 
            border-color: rgba(255, 255, 255, 0.6); 
            background: rgba(0, 0, 0, 0.65);
            box-shadow: 0 20px 60px rgba(0,0,0,0.8), 0 0 30px rgba(16, 185, 129, 0.2);
            transform: translateX(-50%) translateY(-5px);
        }

        #user-input {
            flex: 1;
            background: transparent;
            border: none;
            outline: none;
            color: white;
            font-size: 1.1rem;
            font-weight: 300;
            padding: 12px;
        }
        #user-input::placeholder { color: var(--text-muted); opacity: 0.8; }

        .button-common {
            width: 48px; height: 48px;
            border-radius: 50%;
            border: 1px solid rgba(255,255,255,0.1);
            background: rgba(255,255,255,0.05);
            display: flex; justify-content: center; align-items: center;
            cursor: pointer;
            color: #fff;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            flex-shrink: 0;
        }
        .button-common svg { width: 22px; height: 22px; stroke-width: 1.8; }
        .button-common:hover { 
            background: rgba(255,255,255,0.15); 
            border-color: rgba(255,255,255,0.4);
            transform: scale(1.1) translateY(-2px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        }
        .button-common:active { transform: scale(0.95); }

        #send-btn { 
            background: var(--accent-gradient); 
            border: none;
            box-shadow: 0 4px 15px rgba(16, 185, 129, 0.4);
        }
        #send-btn:hover { 
            box-shadow: 0 8px 25px rgba(16, 185, 129, 0.6);
            border: 1px solid rgba(255,255,255,0.5);
        }

        #mic-btn.recording { 
            background: #ef4444; border: none;
            animation: pulseRecord 1.5s infinite;
        }
        @keyframes pulseRecord {
            0% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.6); transform: scale(1); }
            50% { box-shadow: 0 0 0 15px rgba(239, 68, 68, 0); transform: scale(1.05); }
            100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); transform: scale(1); }
        }

        #image-upload-input { display: none; }
    </style>"""
    
    content = content[:style_start] + new_css + content[style_end:]

with open("index_2.html", "w") as f:
    f.write(content)

print("Updated index_2.html to match background video and dynamic animations!")
