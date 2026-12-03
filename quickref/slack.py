from skhd import chord_name

CMD, SHIFT, ALT, CTRL = "cmd", "shift", "alt", "ctrl"

SHORTCUTS = [
    ({CMD}, "N", "New\nmsg", "Compose a new message"),
    ({CMD}, "Z", "Unsend", "Unsend a message, or undo formatting"),
    ({CMD}, ",", "Prefs", "Open preferences"),
    ({CMD}, ".", "Right\nsidebar", "Hide the right sidebar"),
    ({CMD}, "O", "Upload", "Upload a file"),
    ({CMD}, "G", "Search", "Start a search"),
    ({CMD}, "F", "Find", "Search in the current conversation"),
    ({CMD}, "W", "Close", "Close window"),
    ({CMD}, "Q", "Quit", "Quit Slack"),
    ({CMD}, "J", "Jump\nunread", "Jump to the most recent unread message in a conversation"),
    ({CMD}, "[", "Back", "Go back in history"),
    ({CMD}, "]", "Fwd", "Go forward in history"),
    ({CMD}, "B", "Bold", "Bold selected text"),
    ({CMD}, "I", "Italic", "Italicize selected text"),
    ({CMD}, "U", "Under\nline", "Underline selected text"),
    *(({CMD}, str(n), f"WKSP\n{n}", f"Switch to workspace {n}") for n in range(1, 10)),
    ({CMD, SHIFT}, "K", "DMs", "Browse DMs"),
    ({CMD, SHIFT}, "Y", "Status", "Set your status"),
    ({CMD, SHIFT}, "N", "New\ncanvas", "Create a new canvas"),
    ({CMD, SHIFT}, "J", "Down\nloads", "View all downloaded files"),
    ({CMD, SHIFT}, "Enter", "Snippet", "Create a new snippet"),
    ({CMD, SHIFT}, "\\", "React", "Add an emoji reaction to a message"),
    ({CMD, SHIFT}, "H", "Huddle", "Start, join, leave, or end a huddle"),
    ({CMD, SHIFT}, "Space", "Mute", "Toggle mute on a huddle"),
    ({CMD, SHIFT}, "W", "Reopen", "Reopen last closed window"),
    ({CMD, SHIFT}, "E", "People", "Open the People view"),
    ({CMD, SHIFT}, "M", "Activity", "Open the Activity view"),
    ({CMD, SHIFT}, "T", "Threads", "Open the Threads view"),
    ({CMD, SHIFT}, "L", "Channels", "Browse channels"),
    ({CMD, SHIFT}, "I", "Details", "Open conversation details"),
    ({CMD, SHIFT}, "A", "All\nunreads", "Open the All unreads view"),
    ({CMD, SHIFT}, "S", "WKSP\nswitcher", "Expand or collapse the workspace switcher"),
    ({CMD, SHIFT}, "X", "Strike", "Strikethrough selected text"),
    ({CMD, SHIFT}, "U", "Link", "Hyperlink selected text"),
    ({CMD, SHIFT}, "9", "Quote", "Quote selected text"),
    ({CMD, SHIFT}, "C", "Code", "Code selected text"),
    ({CMD, SHIFT}, "8", "Bullets", "Format selected text as a bulleted list"),
    ({CMD, SHIFT}, "7", "Numbered", "Format selected text as a numbered list"),
    ({CMD, SHIFT}, "F", "Mark\ndown", "Apply markdown formatting"),
    ({CMD, ALT, SHIFT}, "C", "Code block", "Codeblock selected text"),
    ({CTRL, CMD}, "F", "Full screen", "Toggle full screen view"),
    ({ALT}, "↑", "Prev channel", "Jump to previous channel or DM in the sidebar"),
    ({ALT}, "↓", "Next channel", "Jump to next channel or DM in the sidebar"),
    ({ALT, SHIFT}, "↑", "Prev unread", "Jump to previous unread channel or DM"),
    ({ALT, SHIFT}, "↓", "Next unread", "Jump to next unread channel or DM"),
    ({CTRL}, "1", "Home", "Open the Home view"),
    ({CTRL}, "0", "More", "Open the More view"),
    ({CTRL}, "Tab", "Next\nWKSP", "Switch to next workspace"),
    ({CTRL}, "PgUp", "Prev\ntab", "Switch to previous tab"),
    ({CTRL}, "PgDn", "Next\ntab", "Switch to next tab"),
    ({CTRL, SHIFT}, "Tab", "Prev WKSP", "Switch to previous workspace"),
    (set(), "E", "Edit", "Edit a message you sent"),
    (set(), "⌫", "Delete", "Delete a message you sent"),
    (set(), "T", "Thread", "Open or reply to a thread"),
    (set(), "F", "Forward", "Forward a message"),
    (set(), "P", "Pin", "Pin or unpin a message"),
    (set(), "A", "Save", "Save a message, or remove it from Saved"),
    (set(), "U", "Unread\nabove", "Mark all messages above the focused one as unread"),
    (set(), "M", "Remind", "Create a reminder about a message"),
    (set(), "R", "React", "Add an emoji reaction to a message"),
    (set(), "Esc", "Mark\nread", "Mark all messages in the current conversation as read"),
    (set(), "F6", "Next section", "Move focus to the next section"),
    (set(), "F1", "Help", "Open Help"),
    ({SHIFT}, "Esc", "Mark all read", "Mark all messages as read"),
    ({SHIFT}, "F6", "Prev section", "Move focus to the previous section"),
]

MIN_TAB_BINDINGS = 3
TAB_ORDER = [{CMD}, {CMD, SHIFT}, {CTRL}, set()]


def chord(mods, key):
    return f"{chord_name(mods) if mods else ''}{key}"


def descriptions():
    return {(frozenset(m), k): d for m, k, _, d in SHORTCUTS}


def layers(on_base):
    grouped = {}
    for mods, key, label, _ in SHORTCUTS:
        grouped.setdefault(frozenset(mods), {})[key] = label
    tabs = [
        (f"Slack {chord_name(mods) if mods else 'msg'}", mods, grouped[mods])
        for mods in map(frozenset, TAB_ORDER)
        if sum(k in on_base for k in grouped.get(mods, {})) >= MIN_TAB_BINDINGS
    ]
    tabbed = {mods for _, mods, _ in tabs}
    others = [
        f"{chord(mods, k)}: {v}".replace("\n", " ")
        for mods, keys in grouped.items() if mods not in tabbed for k, v in keys.items()
    ]
    return tabs, others


if __name__ == "__main__":
    base = {"N", "Z", "O", "K", "Y", "H", "E", "T", "F", "1", "0", "Tab"}
    tabs, others = layers(base)
    assert [name for name, _, _ in tabs] == ["Slack ⌘", "Slack ⌘⇧", "Slack ⌃", "Slack msg"], tabs
    assert "⌥↑: Prev channel" in others and "⌃⇧Tab: Prev WKSP" in others, others
    assert descriptions()[(frozenset({CTRL}), "1")] == "Open the Home view"
    print("ok")
