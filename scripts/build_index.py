#!/usr/bin/env python3
"""Rebuild index.json from the files in illustrations/.

Run from the repo root:  python3 scripts/build_index.py
Hand-written descriptions/tags for the scene illustrations live in META below;
icons get tags from their file name plus the SYNONYMS map. To add a new drawing,
drop the SVG in the right folder, add a META entry (optional), and re-run.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "illustrations")

META = {
    # ecommerce
    "air-delivery": ("Parcel floating on balloons from a building to a map pin", "delivery shipping logistics parcel package balloons location order tracking"),
    "analyzing-market-price": ("Man taking notes beside a rising bar chart, coins and dollar sign", "pricing analysis research market chart finance money notes growth"),
    "buy-domain": ("Man carrying a URL bar towards a little storefront", "domain website launch store shop online business url start"),
    "chat-service-circle": ("Email, chat bubbles and a document in a dashed cycle", "communication support customer service chat email messages workflow loop"),
    "contactless-payment-1": ("Bearded man holding a card reader next to boxes", "payment checkout pos card contactless retail buy"),
    "easy-shopping": ("Woman on a box shopping on her phone, bags and shirts floating", "shopping mobile app ecommerce online buy phone customer"),
    "gift-card": ("Gift card with a bow", "gift voucher present reward promotion card"),
    "improve-conversion-rate": ("Oil can dripping onto gears", "optimization conversion process improve efficiency maintenance gears"),
    "launch-project": ("Small rocket taking off", "launch start rocket release new project startup ship"),
    "marketing": ("Man with a megaphone announcing products in speech bubbles", "marketing announcement promotion campaign advertising megaphone sale"),
    "newtons-cradle-in-full-stop": ("Newton's cradle with coin balls", "momentum finance money balance chain reaction stop pause"),
    "notification": ("Ringing bell with a paper plane", "notification alert bell reminder message update"),
    "reduce-customer-churn": ("Basket with a dashed path", "churn retention customer loyalty basket cart keep"),
    "secured-payment": ("Shield with check beside a credit card", "security secure payment trust protection card safe checkout"),
    "willingness-to-pay": ("Hand holding a bouquet of coins", "pricing willingness pay money offer value coins"),
    # notion club
    "bill": ("Worried man surrounded by receipts and cards", "bills expenses receipts finance stress money budget invoices"),
    "improve-signup-experience": ("Pencil drawing a loop", "signup onboarding write draw sign signature edit create"),
    "ranking": ("Person holding up a big star", "ranking rating star review award success top winner"),
    "scale-a-process": ("Binders falling like dominoes", "process scale domino effect documents files chain"),
    "woman-typing-on-laptop": ("Woman with glasses typing on a laptop, chat bubbles and a page flying out (adapted from woman-typing-on-machine)", "laptop computer typing working writing work person woman screen productivity ai workflow focus"),
    # office club
    "growing": ("Man climbing steps carrying a giant pencil", "growth progress career steps improvement climb learning"),
    "lighthouse": ("Lighthouse on a rock shining beams", "guidance vision direction mission strategy help lighthouse"),
    "puzzle": ("Two puzzle pieces connecting", "puzzle fit solution teamwork integration match partnership"),
    "thinking": ("Woman thinking over small blocks on a table", "thinking planning problem solving idea consider decision"),
    # custom (drawn with Claude in the same style)
    "girl-at-laptop": ("Girl with curly hair and glasses at a desk, looking at her laptop screen, plant beside", "laptop computer screen working work desk woman girl focus study remote office typing"),
    # wallpapers
    "delivery": ("Skateboarder holding up a parcel (phone wallpaper)", "delivery parcel skateboard fast courier"),
    "interview": ("Microphone and phone in hands around a table (call background)", "interview podcast meeting recording press"),
    "napping": ("Person napping on a chair by a window with books (phone wallpaper)", "rest nap relax break tired sleep"),
    "plane": ("Three passengers at plane windows (phone wallpaper)", "travel plane flight trip vacation"),
    "spying": ("Two curly-haired people peeking in (phone wallpaper)", "spying peeking curious sneak watching"),
    "window-view": ("Two windows and a shelf (call background)", "home office window room background calm"),
    "work-efficient": ("Rabbit leaping (phone wallpaper)", "fast speed efficient productivity quick rabbit"),
}

SYNONYMS = {
    "bell": "notification alert", "comment": "chat message", "inbox": "mail email", "inboxes": "mail email",
    "user": "person profile account", "users": "people team group", "avatar": "person profile face",
    "calendar": "date schedule event", "clipboard": "tasks checklist", "list": "tasks items",
    "diagram": "flow chart structure", "doughnut": "chart pie", "poll": "chart survey vote",
    "table": "grid database spreadsheet", "kanban": "board tasks", "timeline": "schedule roadmap",
    "folder": "files directory", "file": "document", "code": "developer programming", "brackets": "code",
    "api": "developer integration", "server": "hosting backend", "browser": "website web",
    "rocket": "launch startup", "truck": "delivery shipping", "dolly": "moving delivery", "paper": "send",
    "plane": "send", "award": "prize achievement", "medal": "prize achievement", "ranking": "leaderboard",
    "check": "done complete success", "ok": "approve thumbs", "x": "close cancel", "slash": "off disabled",
    "exclamation": "warning error", "info": "information help", "question": "help faq",
    "house": "home", "briefcase": "work job business", "microphone": "audio voice record",
    "video": "camera call", "link": "url chain", "share": "send forward", "print": "printer",
    "pencil": "edit write", "pen": "edit write", "scissors": "cut", "recycle": "reuse",
    "power": "shutdown", "fingerprint": "security identity", "gauge": "speed performance meter",
    "percent": "discount sale", "percentage": "discount commission", "shopping": "cart ecommerce",
    "catching": "capture leads", "net": "capture leads", "sticker": "label", "quotes": "testimonial quote",
    "sidebar": "layout panel", "layout": "page structure", "peek": "panel preview", "grip": "drag handle",
    "dragging": "drag gesture", "pressing": "click tap", "infinity": "loop unlimited", "guides": "guide",
    "butterfly": "nature", "dog": "pet animal", "picking": "harvest", "fruit": "harvest",
}

ICON_CATEGORY = [
    (r"^(arrow|chevron|share)", "arrows"), (r"^bell", "alert"), (r"^(butterfly|dog)", "animals"),
    (r"^avatar", "avatars"), (r"^house", "buildings"), (r"^(guides|scale|briefcase)", "business"),
    (r"^(diagram|doughnut|node|square-poll)", "charts"), (r"^(code|brackets|api|browser)", "coding"),
    (r"^(comment|inbox)", "communication"), (r"^(laptop|microphone|power|print|server|video)", "devices"),
    (r"^(delete|link|pen|pencil|recycle|scissors)", "editing"),
    (r"^(folder|file|reference|sticker|collection|clipboard)", "files"),
    (r"^(check-hand|dragging|fingerprint|hand|ok|percentage|picking|pressing|recording)", "hand"),
    (r"^(grip|layout|list-square|sidebar|text-|three|timeline|full-page|kanban|side-peek)", "layout"),
    (r"^ellipsis", "menu"), (r"^(dolly|shopping)", "shopping"), (r"^(award|catching|medal|ranking)", "sports"),
    (r"^(list|table)", "text-formatting"), (r"^calendar", "time"), (r"^(paper-plane|rocket|truck)", "transportation"),
    (r"^(user)", "people"), (r"^gauge", "automotive"),
]


def icon_category(name):
    for pat, cat in ICON_CATEGORY:
        if re.search(pat, name):
            return cat
    return "symbols"


def size_of(path):
    head = open(path, encoding="utf-8", errors="ignore").read(600)
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', head)
    return f"{float(m.group(1)):g}x{float(m.group(2)):g}" if m else None


def main():
    items = []
    for set_name in sorted(os.listdir(LIB)):
        set_dir = os.path.join(LIB, set_name)
        styles = [s for s in ("regular", "duotone") if os.path.isdir(os.path.join(set_dir, s))]
        names = set()
        if styles:
            for s in styles:
                names.update(f[:-4] for f in os.listdir(os.path.join(set_dir, s)) if f.endswith(".svg"))
        else:
            names.update(f[:-4] for f in os.listdir(set_dir) if f.endswith(".svg"))
        for name in sorted(names):
            files = {}
            if styles:
                for s in styles:
                    p = os.path.join(set_dir, s, name + ".svg")
                    if os.path.exists(p):
                        files[s] = os.path.relpath(p, ROOT)
            else:
                files["regular"] = os.path.relpath(os.path.join(set_dir, name + ".svg"), ROOT)
            words = name.split("-")
            if name in META:
                desc, tags = META[name]
                tags = tags.split()
            else:
                desc = name.replace("-", " ")
                tags = [w for w in words if not w.isdigit()]
            for w in words:
                tags += SYNONYMS.get(w, "").split()
            entry = {
                "name": name,
                "set": set_name,
                "kind": "icon" if set_name == "icons" else ("wallpaper" if set_name == "wallpapers" else "illustration"),
                "description": desc,
                "tags": sorted(set(tags)),
                "size": size_of(os.path.join(ROOT, next(iter(files.values())))),
                "files": files,
            }
            if set_name == "icons":
                entry["category"] = icon_category(name)
            items.append(entry)
    out = {"count": len(items), "items": items}
    with open(os.path.join(ROOT, "index.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(f"index.json: {len(items)} drawings, {sum(len(i['files']) for i in items)} files")


if __name__ == "__main__":
    main()
