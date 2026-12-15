# gui/theme.py – Shared design tokens for Spice Garden Restaurant Billing System

# Primary Brand Colors (Spice Garden Emerald & Leaf Green)
PRIMARY       = "#087443"   # Deep emerald green
PRIMARY_DARK  = "#064E3B"   # Dark green
PRIMARY_LIGHT = "#E8F7EE"   # Light green mint tint
PRIMARY_HOVER = "#065F38"   # Darker emerald for button hover
ACCENT_GREEN  = "#10B981"   # Fresh leaf green

# Surfaces & Backgrounds
BG_PAGE       = "#F5F9F7"   # Soft white with subtle green tint
BG_CARD       = "#FFFFFF"   # Clean white card surface
BG_CARD_ALT   = "#F8FAFC"   # Slight off-white for headers/table rows
BG_SIDEBAR    = "#064E3B"   # Dark green sidebar
SIDEBAR_HOVER = "#0A5C47"   # Hover state in sidebar
SIDEBAR_ACTIVE = "#087443"  # Active nav item background
SIDEBAR_TEXT  = "#D1E7DD"   # Subtle mint text in sidebar
SIDEBAR_TEXT_ACTIVE = "#FFFFFF"

# Typography Colors
TEXT_PRI      = "#17211D"   # Dark charcoal for primary headings/text
TEXT_SEC      = "#64716A"   # Readable slate gray for secondary labels
TEXT_MUTED    = "#94A3B8"   # Muted placeholder / hint text
BORDER        = "#DFE9E3"   # Clean soft border
BORDER_FOCUS  = "#087443"   # Focus state border

# Status & Alert Colors
SUCCESS       = "#087443"
SUCCESS_BG    = "#E8F7EE"
WARNING       = "#D97706"
WARNING_BG    = "#FEF3C7"
DANGER        = "#DC4545"
DANGER_BG     = "#FEE2E2"
INFO          = "#2563EB"
INFO_BG       = "#EFF6FF"
PURPLE        = "#7C3AED"
PURPLE_BG     = "#F3E8FF"

# Backward Compatibility Aliases
BG_DARK       = BG_PAGE
ACCENT        = PRIMARY
ACCENT2       = INFO
ENTRY_FG      = "#FFFFFF"
ENTRY_BORDER  = BORDER
BTN_PRIMARY   = PRIMARY
BTN_HOVER     = PRIMARY_HOVER

# Typography Hierarchy
FONT_TITLE    = ("Segoe UI", 20, "bold")
FONT_H1       = ("Segoe UI", 18, "bold")
FONT_H2       = ("Segoe UI", 14, "bold")
FONT_H3       = ("Segoe UI", 12, "bold")
FONT_BODY     = ("Segoe UI", 11)
FONT_BODY_BOLD= ("Segoe UI", 11, "bold")
FONT_SMALL    = ("Segoe UI", 10)
FONT_SMALL_BOLD = ("Segoe UI", 10, "bold")
FONT_TINY     = ("Segoe UI", 9)
FONT_MONO     = ("Consolas", 10)

# Sidebar Navigation Structure
NAV_ITEMS = [
    ("Dashboard",          "📊", "dashboard"),
    ("Menu Management",    "🍽", "menu"),
    ("Order Management",   "📋", "orders"),
    ("Kitchen Inventory",  "🥬", "inventory"),
    ("Billing",            "🧾", "billing"),
    ("Billing History",    "🕒", "billing_history"),
    ("Customer Management","👥", "customers"),
    ("System Settings",    "⚙", "settings"),
    ("Activity Logs",      "📝", "activity"),
    ("Bug Tracker",        "🐛", "bugs"),
    ("Quality Dashboard",  "📈", "reports"),
    ("Error Logs",         "⚠️", "logs"),
]
