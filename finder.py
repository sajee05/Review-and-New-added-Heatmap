# -*- coding: utf-8 -*-

"""
Finder extensions for Dual-Mode (New Added and Reviews)
"""

import re
from typing import TYPE_CHECKING, List, Optional
from aqt import mw

if TYPE_CHECKING:
    from aqt.browser.table import SearchContext

_re_aid = re.compile(r"^aid:([0-9]+):([0-9]+)$")
_re_rid = re.compile(r"^rid:([0-9]+):([0-9]+)$")

def find_custom_query(search: str) -> Optional[List[int]]:
    if search.startswith("aid"):
        match = _re_aid.match(search)
        if match:
            return mw.col.db.list("SELECT id FROM cards where id between ? and ?", int(match[1]), int(match[2]))
    elif search.startswith("rid"):
        match = _re_rid.match(search)
        if match:
            return mw.col.db.list("SELECT id FROM cards where id in (SELECT cid FROM revlog where id between ? and ?)", int(match[1]), int(match[2]))
    return None

def on_browser_will_search(search_context: "SearchContext"):
    found_ids = find_custom_query(search_context.search)
    if found_ids is None:
        return

    if hasattr(search_context, "card_ids"):
        search_context.card_ids = found_ids  # type: ignore[attr-defined]
    else:
        search_context.ids = found_ids  # type: ignore[assignment]


# HOOKS
######################################################################

def initialize_finder():
    from aqt.gui_hooks import browser_will_search
    browser_will_search.append(on_browser_will_search)
