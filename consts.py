# -*- coding: utf-8 -*-

"""
Addon-wide constants
"""

from ._version import __version__

MEMBERS_CREDITED = MEMBERS_TOP = ()

__all__ = ["ADDON"]

# PROPERTIES DESCRIBING ADDON

class ADDON:
    """Class storing general add-on properties
    Property names need to be all-uppercase with no leading underscores
    """

    NAME = "Review and New Added Heatmap"
    MODULE = "new_added_heatmap"
    REPO = "new-added-heatmap"
    ID = "1842249105"
    VERSION = __version__
    LICENSE = "GNU AGPLv3"
    AUTHORS = (
        {
            "name": "Aristotelis P. (Glutanimate)",
            "years": "2016-2022",
            "contact": "https://glutanimate.com",
        },
    )
    AUTHOR_MAIL = "ankiglutanimate@gmail.com"
    LIBRARIES = (
        {
            "name": "d3.js",
            "version": "v3.5.17",
            "author": "Mike Bostock",
            "license": "BSD license",
            "url": "https://d3js.org/",
        },
        {
            "name": "cal-heatmap",
            "version": "v3.6.3.2-anki",
            "author": "Wan Qi Chen",
            "license": "MIT license",
            "url": "https://github.com/glutanimate/cal-heatmap",
        },
    )
    CONTRIBUTORS = ()
    SPONSORS = ()
    MEMBERS_CREDITED = MEMBERS_CREDITED
    MEMBERS_TOP = MEMBERS_TOP
    LINKS = {}