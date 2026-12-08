import glob
import os
import re
import sys

LEADER = "["

LABELS = {
    "j": ("←", "Left (remapped from h)"),
    "k": ("↓", "Down (remapped from j)"),
    "l": ("↑", "Up (remapped from k)"),
    ";": ("→", "Right (remapped from l)"),
    "h": ("Repeat\nf/t", "Repeat the last f/t (remapped from ;)"),
    "jk": ("Esc", "Leave insert mode"),
    "zR": ("Open\nfolds", "Open all folds"),
    "zM": ("Close\nfolds", "Close all folds"),
    "<F2>": ("Prev tab", "Previous tab"),
    "<F3>": ("Next tab", "Next tab"),
    "<F4>": ("Format", "Autoformat the buffer"),
    "<F5>": ("Open (", "Jump to the unmatched ( before the cursor"),
    "<F6>": ("Close )", "Jump to the unmatched ) after the cursor"),
    "<F7>": ("Undo tree", "Toggle the undo tree"),
    "<F12>": ("Reload", "Reload init.lua"),
    "<C-k>": ("Prev lint", "Previous ALE problem"),
    "<C-j>": ("Next lint", "Next ALE problem"),
    "[a": ("Ag", "Ag search from the project root"),
    "[f": ("Files", "Find files from the project root"),
    "[g": ("Git\nfiles", "Find git files from the project root"),
    "[t": ("Git\nfiles", "Find git files from the project root"),
    "[l": ("Lines", "Search lines from the project root"),
    "[b": ("Buffers", "Switch buffer"),
    "[n": ("NC\nfiles", "Find files in ~/src/north-capital"),
    "[/": ("Live\ngrep", "Live grep with args"),
    "[*": ("Grep\nword", "Grep the word under the cursor"),
    "[ev": ("Edit vimrc", "Edit init.lua"),
    "[ep": ("Edit in project", "Edit a file from the project root"),
    "[rg": ("Rg", "Rg search from the project root"),
    "[cc": ("Toggle", "Toggle Claude Code"),
    "[cf": ("Focus", "Focus Claude Code"),
    "[cr": ("Resume", "Resume a Claude Code session"),
    "[cC": ("Continue", "Continue the last Claude Code session"),
    "[cm": ("Model", "Select the Claude model"),
    "[cb": ("Add\nbuffer", "Add the current buffer to Claude"),
    "[cs": ("Send", "Send the selection to Claude"),
    "[ca": ("Accept\ndiff", "Accept Claude's diff"),
    "[cd": ("Deny\ndiff", "Deny Claude's diff"),
}

SET = re.compile(r"""keymap\.set\(\s*(\{[^}]*\}|'[^']*'|"[^"]*")\s*,\s*(['"])(.+?)\2\s*,""")
LAZY = re.compile(r"""^\s*\{\s*(['"])(<[^'"]+|[^'"/]{1,4})\1\s*,\s*(['"])(.*?)\3\s*,([^{}]*)\}""", re.M)
DESC = re.compile(r"""desc\s*=\s*(['"])(.*?)\1""")
MIN_TAB_BINDINGS = 3
FKEYS = "<F>"


def call_end(text, start):
    depth, quote = 1, None
    for i in range(start, len(text)):
        c = text[i]
        if quote:
            quote = None if c == quote else quote
        elif c in "'\"":
            quote = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if not depth:
                return i
    return len(text)


def config_files(root):
    return [os.path.join(root, "init.lua"), *sorted(glob.glob(os.path.join(root, "lua", "**", "*.lua"), recursive=True))]


def parse(text):
    found = []
    for match in SET.finditer(text):
        modes = re.findall(r"['\"](\w)['\"]", match[1])
        desc = DESC.search(text[match.end():call_end(text, match.end())])
        found.append((set(modes), match[3], desc[2] if desc else ""))
    for match in LAZY.finditer(text):
        mode = re.search(r"""mode\s*=\s*['"](\w)['"]""", match[5])
        desc = DESC.search(match[5])
        found.append(({mode[1] if mode else "n"}, match[2], desc[2] if desc else match[4]))
    return [(modes, lhs.replace("<leader>", LEADER), desc) for modes, lhs, desc in found]


def tokens(lhs):
    return re.findall(r"<[^>]+>|.", lhs)


def describe(lhs, desc):
    if lhs in LABELS:
        return LABELS[lhs]
    print(f"vim: no label for {lhs!r}", file=sys.stderr)
    return (desc or lhs)[:10], desc or lhs


def layers(text, on_base, on_function=frozenset()):
    grouped, others, tips = {}, [], {}
    for modes, lhs, desc in parse(text):
        label, description = describe(lhs, desc)
        fkey = re.fullmatch(r"<(F\d+)>", lhs)
        if fkey and modes & {"n", "v", "o"} and fkey[1] in on_function:
            grouped.setdefault(FKEYS, {})[fkey[1]] = label
            tips[(FKEYS, fkey[1])] = f"{description} · {lhs}"
            continue
        *prefix, key = tokens(lhs)
        legend = key.upper()
        drawable = modes & {"n", "v", "o"} and not key.isupper() and legend in on_base and all(len(t) == 1 for t in prefix)
        if not drawable:
            others.append(f"{lhs}: {label}".replace("\n", " "))
            continue
        grouped.setdefault("".join(prefix), {})[legend] = label
        visual = " (visual)" if modes == {"v"} else ""
        tips[("".join(prefix), legend)] = f"{description} · {lhs}{visual}"
    tabs = []
    for prefix in sorted(grouped, key=lambda p: (len(p), p)):
        if len(grouped[prefix]) >= MIN_TAB_BINDINGS:
            fkeys = prefix == FKEYS
            name = "Vim F-keys" if fkeys else f"Vim {prefix}".strip()
            tabs.append((name, prefix, grouped[prefix], "Function" if fkeys else None))
        elif prefix == FKEYS:
            others += [f"<{k}>: {v}".replace("\n", " ") for k, v in grouped[prefix].items()]
        else:
            others += [f"{prefix}{k.lower()}: {v}".replace("\n", " ") for k, v in grouped[prefix].items()]
    return tabs, list(dict.fromkeys(others)), tips


if __name__ == "__main__":
    sample = (
        "vim.keymap.set({'n', 'v', 'o'}, 'j', 'h', { noremap = true })\n"
        "vim.keymap.set('n', '<leader>f', ':Files<CR>', {silent = true})\n"
        "vim.keymap.set('n', '<leader>b', ':Buffers<CR>')\n"
        "keymap.set('n', '<leader>/', function()\n  x()\nend, { desc = 'Live grep with args' })\n"
        "vim.keymap.set('i', 'jk', '<Esc>', {noremap = true})\n"
        "vim.keymap.set('n', '<F2>', ':tabp<CR>')\n"
        "vim.keymap.set('n', '<F3>', ':tabn<CR>')\n"
        "vim.keymap.set('n', '<F7>', ':UndotreeToggle<CR>')\n"
        '  { "<leader>l", nil, desc = "AI/Claude Code" },\n'
        '  { "<leader>cs", "<cmd>ClaudeCodeSend<cr>", mode = "v", desc = "Send to Claude" },\n'
        '  { "kevinhwang91/nvim-ufo", dependencies = { "x" } },\n'
    )
    assert parse(sample) == [
        ({"n", "v", "o"}, "j", ""), ({"n"}, "[f", ""), ({"n"}, "[b", ""),
        ({"n"}, "[/", "Live grep with args"), ({"i"}, "jk", ""), ({"n"}, "<F2>", ""),
        ({"n"}, "<F3>", ""), ({"n"}, "<F7>", ""),
        ({"v"}, "[cs", "Send to Claude"),
    ], parse(sample)
    tabs, others, tips = layers(sample, {"J", "F", "B", "/", "S"}, {"F2", "F3", "F7"})
    assert [(name, keys, layer) for name, _, keys, layer in tabs] == [
        ("Vim [", {"F": "Files", "B": "Buffers", "/": "Live\ngrep"}, None),
        ("Vim F-keys", {"F2": "Prev tab", "F3": "Next tab", "F7": "Undo tree"}, "Function"),
    ], tabs
    assert others == ["jk: Esc", "j: ←", "[cs: Send"], others
    assert tips[(FKEYS, "F7")] == "Toggle the undo tree · <F7>"
    assert tips[("[c", "S")] == "Send the selection to Claude · [cs (visual)"
    print("ok")
