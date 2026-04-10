import os

with open("index_2.html", "r") as f:
    content = f.read()

style_start = content.find("<style>")
style_end = content.find("</style>") + len("</style>")

attractive_css = """<style>
        :root {
            /* Vibrant Modern SaaS Theme */
            --glass-bg: rgba(15, 23, 42, 0.4); /* Deep cool glass */
            --glass-border: rgba(255, 255, 255, 0.15);
            --glass-highlight: rgba(255, 255, 255, 0.25);
            --accent-primary: #3b82f6; /* Vivid blue */
            --accent-gradient: linear-gradient(135deg, #6366f1, #0ea5e9);
            --text-main: #ffffff;
            --text-muted: #cbd5e1;
        }

        * { margin: 0; padding: 0; box-sizing: border-box; font-family: "Outfit", sans-serif; }

        body {
            height: 100vh;
            background: #0f172a url("vibrant_aurora.png") center/cover no-repeat;
            display: flex;
            justify-content: center;
            align-items: center;
            color: var(--text-main);
            overflow: hidden;
            letter-spacing: 0.3px;
        }

        /* Float the container subtly */
        @keyframes float {
            0% { transform: translateY(0px); }
            50% { transform: translateY(-8px); }
            100% { transform: translateY(0px); }
        }

        .glass-container {
            width: 95vw;
            max-width: 1200px;
            height: 90vh;
            background: var(--glass-bg);
            backdrop-filter: blur(40px) saturate(150%);
            -webkit-backdrop-filter: blur(40px) saturate(150%);
            border: 1px solid var(--glass-border);
            border-radius: 24px;
            display: flex;
            flex-direction: column;
            position: relative;
            box-shadow: 0 25px 80px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.2);
            overflow: hidden;
            animation: float 8s ease-in-out infinite;
        }

        /* --- Top Navigation --- */
        .top-nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 20px 48px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            background: rgba(0, 0, 0, 0.15);
            z-index: 30;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 16px;
        }

        #logo {
            height: 52px;
            object-fit: contain;
            filter: drop-shadow(0 4px 6px rgba(0,0,0,0.3));
            transition: all 0.4s ease;
        }

        .brand h1 {
            font-size: 22px;
            font-weight: 400;
            letter-spacing: 1.5px;
            color: #fff;
            text-transform: uppercase;
        }

        /* --- Language Select --- */
        #language-select { position: relative; }
        #lang-btn {
            background: rgba(255, 255, 255, 0.05);
            color: var(--text-main);
            border: 1px solid rgba(255, 255, 255, 0.15);
            padding: 8px 24px;
            border-radius: 50px; /* Pill shape */
            cursor: pointer;
            font-size: 0.9rem;
            font-weight: 400;
            letter-spacing: 1px;
            transition: all 0.3s ease;
            backdrop-filter: blur(10px);
        }
        #lang-btn:hover { 
            background: rgba(255, 255, 255, 0.15); 
            border-color: rgba(255, 255, 255, 0.4); 
            box-shadow: 0 0 15px rgba(255,255,255,0.1);
        }
        
        #lang-options {
            display: none;
            position: absolute;
            top: calc(100% + 10px);
            right: 0;
            width: 140px;
            background: rgba(15, 23, 42, 0.85);
            backdrop-filter: blur(30px);
            border-radius: 12px;
            border: 1px solid var(--glass-border);
            list-style: none;
            overflow: hidden;
            box-shadow: 0 15px 40px rgba(0,0,0,0.6);
            z-index: 100;
        }
        #lang-options li {
            padding: 12px 20px;
            cursor: pointer;
            font-size: 0.9rem;
            color: var(--text-muted);
            border-bottom: 1px solid rgba(255,255,255,0.05);
            text-align: right;
            transition: all 0.2s;
        }
        #lang-options li:hover { background: rgba(255,255,255,0.1); color: #fff; }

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
            font-size: 2.5rem;
            font-weight: 300;
            color: #fff;
            text-align: center;
            line-height: 1.4;
            text-shadow: 0 4px 20px rgba(0,0,0,0.5);
        }
        .fade-out { opacity: 0; }

        .chat { display: flex; flex-direction: column; gap: 30px; padding-top: 10px;}

        .message {
            max-width: 75%;
            padding: 20px 26px;
            border-radius: 18px; /* Softer radius */
            font-size: 1.05rem;
            line-height: 1.6;
            font-weight: 300;
            white-space: pre-wrap;
            animation: slideUp 0.5s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
            position: relative;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }

        @keyframes slideUp {
            0% { opacity: 0; transform: translateY(15px); }
            100% { opacity: 1; transform: translateY(0); }
        }

        .message.bot {
            align-self: flex-start;
            background: rgba(30, 41, 59, 0.7); /* Deep elegant slate */
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-top-left-radius: 4px;
            color: #f8fafc;
        }
        .message.bot[data-has-audio="true"] {
            padding-bottom: 40px;
        }

        .message.user {
            align-self: flex-end;
            background: var(--accent-gradient);
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-bottom-right-radius: 4px;
            color: #fff;
            box-shadow: 0 10px 30px rgba(59, 130, 246, 0.3); /* Colorful glow */
        }

        /* --- Markdown Elements --- */
        .message strong { font-weight: 500; color: #fff; text-shadow: 0 1px 2px rgba(0,0,0,0.2); }
        .message ul, .message ol { margin-left: 20px; margin-top: 10px; margin-bottom: 10px; }
        .message li { margin-bottom: 6px; }
        .message p { margin-bottom: 12px; }
        .message h1, .message h2, .message h3 { font-weight: 400; margin-bottom: 12px; margin-top: 16px; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 4px; }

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
            background: rgba(255,255,255,0.08);
            border: 1px solid rgba(255,255,255,0.15);
            border-radius: 50%; /* Circular button */
            width: 32px; height: 32px;
            cursor: pointer;
            color: rgba(255,255,255,0.7);
            display: flex; justify-content: center; align-items: center;
            transition: all 0.3s ease;
        }
        .speak-btn:hover { 
            background: #fff; 
            color: #0f172a;
            transform: scale(1.05);
            box-shadow: 0 4px 15px rgba(255,255,255,0.3);
        }
        .speak-btn svg { width: 14px; height: 14px; }
        .speak-btn.playing { background: var(--accent-primary); color: #fff; border-color: transparent; }

        /* --- Input Dock --- */
        #input-container {
            position: absolute;
            bottom: 35px;
            left: 50%;
            transform: translateX(-50%);
            width: 85%;
            max-width: 900px;
            background: rgba(15, 23, 42, 0.7);
            border: 1px solid rgba(255, 255, 255, 0.15);
            padding: 10px 16px;
            border-radius: 50px; /* Highly pill-shaped */
            display: flex;
            align-items: center;
            gap: 12px;
            box-shadow: 0 20px 50px rgba(0,0,0,0.5), inset 0 2px 4px rgba(255,255,255,0.05);
            backdrop-filter: blur(30px);
            transition: all 0.3s;
        }
        #input-container:focus-within { 
            border-color: rgba(255, 255, 255, 0.4); 
            background: rgba(15, 23, 42, 0.85);
            box-shadow: 0 20px 60px rgba(0,0,0,0.7), 0 0 20px rgba(59, 130, 246, 0.2);
        }

        #user-input {
            flex: 1;
            background: transparent;
            border: none;
            outline: none;
            color: white;
            font-size: 1.05rem;
            font-weight: 300;
            padding: 12px 14px;
        }
        #user-input::placeholder { color: var(--text-muted); opacity: 0.7; }

        .button-common {
            width: 44px; height: 44px;
            border-radius: 50%; /* Circular controls */
            border: none;
            background: transparent;
            display: flex; justify-content: center; align-items: center;
            cursor: pointer;
            color: var(--text-muted);
            transition: all 0.3s ease;
            flex-shrink: 0;
        }
        .button-common svg { width: 22px; height: 22px; stroke-width: 1.8; }
        .button-common:hover { background: rgba(255,255,255,0.1); color: #fff; }

        #send-btn { 
            background: var(--accent-primary); 
            color: #fff; 
            box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4);
        }
        #send-btn:hover { 
            background: #2563eb; 
            transform: scale(1.05);
            box-shadow: 0 6px 20px rgba(59, 130, 246, 0.6);
        }

        #mic-btn.recording { 
            background: #ef4444; color: #fff; 
            animation: pulseRecord 1.5s infinite;
        }
        @keyframes pulseRecord {
            0% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.6); }
            70% { box-shadow: 0 0 0 10px rgba(239, 68, 68, 0); }
            100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
        }

        #image-upload-input { display: none; }
    </style>"""

new_content = content[:style_start] + attractive_css + content[style_end:]

# Restore header text if it was removed in previous step cleanly using python replace
new_content = new_content.replace(
    '<div class="brand">\n                <img id="logo" src="Logo_cropped.png" alt="AgriBot Logo">\n            </div>',
    '<div class="brand">\n                <img id="logo" src="Logo_cropped.png" alt="AgriBot Logo">\n                <h1>AgriBot Pro</h1>\n            </div>'
)

with open("index_2.html", "w") as f:
    f.write(new_content)
print("Updated successfully")
