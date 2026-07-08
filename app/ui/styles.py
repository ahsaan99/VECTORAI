"""
app/ui/styles.py

Central stylesheet for Vector AI Assistant's dark theme.
Keeping this in one place makes it easy to re-skin the app later.
"""

STYLESHEET = """
#Central {
    background-color: #050810;
}

/* ---------- Top bar ---------- */
#TopBar {
    background-color: rgba(10, 14, 24, 0.85);
    border-bottom: 1px solid rgba(64, 220, 255, 60);
}
#AppTitle {
    color: #e8fbff;
    font-size: 18px;
    font-weight: 600;
    letter-spacing: 1px;
}
#UserLabel, #ClockLabel {
    color: #7fd8f2;
    font-size: 13px;
}

/* ---------- Sidebar ---------- */
#Sidebar {
    background-color: rgba(8, 12, 20, 0.9);
    border-right: 1px solid rgba(64, 220, 255, 50);
}
QPushButton#NavButton {
    text-align: left;
    padding: 10px 12px;
    color: #8fa3b8;
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 8px;
    font-size: 14px;
}
QPushButton#NavButton:hover {
    background-color: rgba(64, 220, 255, 18);
    border: 1px solid rgba(64, 220, 255, 60);
    color: #e8fbff;
}
QPushButton#NavButton:checked {
    background-color: rgba(64, 220, 255, 28);
    border: 1px solid #40dcff;
    color: #e8fbff;
    font-weight: 600;
}

/* ---------- Voice page (holographic assistant) ---------- */
#VoicePageContent {
    background-color: transparent;
}
#HoloStatus {
    color: #d9f9ff;
    font-size: 20px;
    font-weight: 500;
    letter-spacing: 2px;
}
QPushButton#MicButton {
    background-color: rgba(64, 220, 255, 30);
    border: 2px solid #40dcff;
    border-radius: 32px;
    font-size: 22px;
    color: #e8fbff;
}
QPushButton#MicButton:hover {
    background-color: rgba(64, 220, 255, 55);
}
QPushButton#MicButton:pressed {
    background-color: rgba(64, 220, 255, 80);
}
#TranscriptPanel {
    background-color: rgba(20, 30, 45, 0.55);
    border: 1px solid rgba(64, 220, 255, 70);
    border-radius: 14px;
    padding: 16px 20px;
    color: #cdeef7;
    font-size: 13px;
}

/* ---------- Page stack / placeholder ---------- */
#PageStack {
    background-color: #14161c;
}
#PlaceholderLabel {
    color: #6b7280;
    font-size: 16px;
}

/* ---------- Chat area ---------- */
#ChatArea {
    background-color: #14161c;
}
#SectionTitle {
    color: #8891a5;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}
QListWidget#MessageList {
    background-color: #1b1e27;
    border: 1px solid #2a2e3a;
    border-radius: 10px;
    color: #e5e7eb;
    padding: 8px;
    font-size: 13px;
}
QLineEdit#ChatInput {
    background-color: #1b1e27;
    border: 1px solid #2a2e3a;
    border-radius: 8px;
    padding: 10px 12px;
    color: #ffffff;
    font-size: 13px;
}
QLineEdit#ChatInput:focus {
    border: 1px solid #3a6df0;
}
QPushButton#SendButton {
    background-color: #3a6df0;
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    font-weight: 600;
}
QPushButton#SendButton:hover {
    background-color: #2f5bd1;
}

/* ---------- Right panel ---------- */
#RightPanel {
    background-color: rgba(8, 12, 20, 0.9);
    border-left: 1px solid rgba(64, 220, 255, 50);
}
#StatLabel {
    color: #7fa8bd;
    font-size: 12px;
}
QProgressBar {
    background-color: rgba(64, 220, 255, 15);
    border: 1px solid rgba(64, 220, 255, 40);
    border-radius: 6px;
    text-align: center;
    color: #e8fbff;
    font-size: 10px;
}
QProgressBar::chunk {
    background-color: #40dcff;
    border-radius: 6px;
}
QListWidget#NotificationList {
    background-color: rgba(20, 30, 45, 0.55);
    border: 1px solid rgba(64, 220, 255, 50);
    border-radius: 8px;
    color: #cdeef7;
    font-size: 12px;
    padding: 6px;
}

/* ---------- Status bar ---------- */
QStatusBar#StatusBar {
    background-color: rgba(10, 14, 24, 0.9);
    border-top: 1px solid rgba(64, 220, 255, 50);
    color: #7fd8f2;
}
QLabel#StatusItem {
    color: #7fd8f2;
    font-size: 12px;
    padding: 0 10px;
}
"""
