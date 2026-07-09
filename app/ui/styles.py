"""
app/ui/styles.py

Holographic dark theme for Vector AI Assistant:
translucent "glass" panels, neon cyan/magenta borders, and a
monospaced sci-fi typeface. Pairs with HoloBackground (painted grid)
and effects.py (glow shadows) for the full 3D-hologram feel.
"""

FONT_STACK = "'Consolas', 'Cascadia Mono', 'Courier New', monospace"

STYLESHEET = f"""
* {{
    font-family: {FONT_STACK};
}}

#Central {{
    background: transparent;
}}

/* ---------- Top bar ---------- */
#TopBar {{
    background-color: rgba(10, 14, 22, 160);
    border-bottom: 1px solid rgba(0, 229, 255, 90);
}}
#AppTitle {{
    color: #7CF9FF;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 3px;
}}
#UserLabel, #ClockLabel {{
    color: #8fd6e8;
    font-size: 12px;
    letter-spacing: 1px;
}}

/* ---------- Sidebar ---------- */
#Sidebar {{
    background-color: rgba(8, 12, 20, 140);
    border-right: 1px solid rgba(0, 229, 255, 70);
}}
QPushButton#NavButton {{
    text-align: left;
    padding: 10px 14px;
    color: #9fb4c4;
    background-color: rgba(0, 229, 255, 8);
    border: 1px solid rgba(0, 229, 255, 40);
    border-radius: 8px;
    font-size: 13px;
    letter-spacing: 1px;
}}
QPushButton#NavButton:hover {{
    background-color: rgba(0, 229, 255, 25);
    border: 1px solid rgba(0, 229, 255, 140);
    color: #eafcff;
}}
QPushButton#NavButton:checked {{
    background-color: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(0, 229, 255, 70),
        stop:1 rgba(255, 0, 229, 40)
    );
    border: 1px solid #00e5ff;
    color: #ffffff;
    font-weight: 700;
}}

/* ---------- Page stack / placeholder ---------- */
#PageStack {{
    background: transparent;
}}
#PlaceholderLabel {{
    color: #5c7a8a;
    font-size: 16px;
    letter-spacing: 2px;
}}

/* ---------- Home / orb page ---------- */
#HomePage {{
    background: transparent;
}}
#OrbStatusLabel {{
    color: #eafcff;
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 4px;
}}
#OrbHint {{
    color: #5c7a8a;
    font-size: 11px;
    letter-spacing: 1px;
}}
QPushButton#DemoButton {{
    padding: 8px 16px;
    color: #9fb4c4;
    background-color: rgba(0, 229, 255, 10);
    border: 1px solid rgba(0, 229, 255, 60);
    border-radius: 16px;
    font-size: 11px;
    letter-spacing: 1px;
}}
QPushButton#DemoButton:hover {{
    background-color: rgba(0, 229, 255, 30);
    border: 1px solid #00e5ff;
    color: #eafcff;
}}

/* ---------- Chat area ---------- */
#ChatArea {{
    background: transparent;
}}
#SectionTitle {{
    color: #7CF9FF;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 3px;
}}
QListWidget#MessageList {{
    background-color: rgba(6, 10, 18, 150);
    border: 1px solid rgba(0, 229, 255, 70);
    border-radius: 12px;
    color: #d6f7ff;
    padding: 10px;
    font-size: 13px;
}}
QListWidget#MessageList::item {{
    padding: 6px 4px;
    border-bottom: 1px solid rgba(0, 229, 255, 25);
}}
QLineEdit#ChatInput {{
    background-color: rgba(6, 10, 18, 170);
    border: 1px solid rgba(0, 229, 255, 90);
    border-radius: 8px;
    padding: 10px 12px;
    color: #eafcff;
    font-size: 13px;
}}
QLineEdit#ChatInput:focus {{
    border: 1px solid #00e5ff;
}}
QPushButton#SendButton {{
    background-color: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 #00b8d9, stop:1 #7a2fe0
    );
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 700;
    letter-spacing: 1px;
}}
QPushButton#SendButton:hover {{
    background-color: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 #00e5ff, stop:1 #9a4dff
    );
}}

/* ---------- Right panel ---------- */
#RightPanel {{
    background-color: rgba(8, 12, 20, 140);
    border-left: 1px solid rgba(0, 229, 255, 70);
}}
#StatLabel {{
    color: #8fd6e8;
    font-size: 11px;
    letter-spacing: 1px;
}}
QProgressBar {{
    background-color: rgba(0, 229, 255, 15);
    border: 1px solid rgba(0, 229, 255, 60);
    border-radius: 7px;
    text-align: center;
    color: #eafcff;
    font-size: 10px;
}}
QProgressBar::chunk {{
    background-color: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 #00e5ff, stop:1 #ff00e5
    );
    border-radius: 6px;
}}
QListWidget#NotificationList {{
    background-color: rgba(6, 10, 18, 150);
    border: 1px solid rgba(0, 229, 255, 60);
    border-radius: 8px;
    color: #b9e6f0;
    font-size: 11px;
    padding: 8px;
}}

/* ---------- Developer console (F12) ---------- */
#DevConsole {{
    background-color: rgba(4, 6, 10, 235);
    border-top: 1px solid #00e5ff;
}}
#DevConsoleTitle {{
    color: #7CF9FF;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}}
QPlainTextEdit#DevConsoleLog {{
    background-color: rgba(0, 0, 0, 120);
    border: 1px solid rgba(0, 229, 255, 40);
    border-radius: 6px;
    color: #7CF9FF;
    font-size: 11px;
    padding: 8px;
}}

/* ---------- Status bar ---------- */
QStatusBar#StatusBar {{
    background-color: rgba(10, 14, 22, 180);
    border-top: 1px solid rgba(0, 229, 255, 90);
    color: #8fd6e8;
}}
QLabel#StatusItem {{
    color: #8fd6e8;
    font-size: 11px;
    padding: 0 12px;
    letter-spacing: 1px;
}}
"""
