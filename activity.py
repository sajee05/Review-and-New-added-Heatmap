# -*- coding: utf-8 -*-

import datetime
import time
from enum import Enum
from typing import TYPE_CHECKING, Dict, List, Literal, NamedTuple, Optional, Sequence, Tuple

from anki.utils import ids2str
from anki.errors import NotFoundError

if TYPE_CHECKING:
    from anki.collection import Collection
    from anki.dbproxy import DBProxy

from .errors import CollectionError
from .libaddon.anki.configmanager import ConfigManager
from .libaddon.debug import isDebuggingOn, logger
from .times import daystart_epoch
from .types import DeckId

MAX_FORECAST_DAYS = 73000

class ActivityType(Enum):
    reviews = 0
    added = 1

class StatsType(Enum):
    streak = 0
    percentage = 1
    cards = 2

class StatsEntry(NamedTuple):
    value: int
    type: StatsType = StatsType.streak

class StatsEntryStreak(StatsEntry):
    value: int
    type: StatsType = StatsType.streak

class StatsEntryPercentage(StatsEntry):
    value: int
    type: StatsType = StatsType.percentage

class StatsEntryCards(StatsEntry):
    value: int
    type: StatsType = StatsType.cards

class StatsReport(NamedTuple):
    streak_max: StatsEntryStreak
    streak_cur: StatsEntryStreak
    pct_days_active: StatsEntryPercentage
    activity_daily_avg: StatsEntryCards

class ActivityReport(NamedTuple):
    activity: Dict[int, int]
    start: Optional[int]
    stop: Optional[int]
    today: int
    offset: int
    stats: StatsReport

class ActivityReporter:
    def __init__(self, col: "Collection", config: ConfigManager):
        self._col = col
        self._db = col.db
        self._config = config

    def get_report(self, limhist=None, limfcst=None, activity_type=None, current_deck_only=False):
        history_start, forecast_stop = self._get_time_limits(limhist, limfcst)
        act_type = self._config["synced"].get("activity_type", "reviews")

        if act_type == "reviews":
            history = self._cards_done_reviews(start=history_start, current_deck_only=current_deck_only)
            forecast = self._cards_due(start=self._today, stop=forecast_stop, current_deck_only=current_deck_only)
        else:
            history = self._cards_done_added(start=history_start, current_deck_only=current_deck_only)
            # FORCE FUTURE BOUNDARIES SO JS CALENDAR DOES NOT CRASH ON NULL
            forecast = [(self._days_from_today(1), 0), (self._days_from_today(365), 0)]

        # Filter out bad database rows
        history = [row for row in history if row[0] is not None] if history else []

        # FORCE PAST BOUNDARIES IF ENTIRELY EMPTY SO JS CALENDAR DOES NOT CRASH ON NULL
        if not history:
            history = [(self._days_from_today(-365), 0), (self._today, 0)]

        return self._get_activity(history=history, forecast=forecast)

    def set_collection(self, col: "Collection"):
        if not col or not col.db:
            raise CollectionError("Anki collection and/or database is not ready")
        self._col = col
        self._db = col.db

    def _get_activity(self, history, forecast=None):
        first_day = history[0][0] if history else 0
        last_day = forecast[-1][0] if forecast else 0

        streak_max, streak_cur, streak_last, current, total, idx = 0, 0, 0, 0, 0, 0
        
        for idx, item in enumerate(history):
            current += 1
            timestamp, activity = item
            try:
                next_timestamp = history[idx + 1][0]
            except IndexError:
                streak_last = current
                next_timestamp = None

            if timestamp + 86400 != next_timestamp:
                if current > streak_max: streak_max = current
                current = 0
            total += activity

        days_learned = idx + 1
        today = self._today

        if history and history[-1][0] in (today, today - 86400):
            streak_cur = streak_last

        avg_cur = int(round(total / max(days_learned, 1)))
        days_total = (today - first_day) / 86400 + 1

        if days_total <= 1:
            pdays = 100
        else:
            pdays = int(round((days_learned / days_total) * 100))

        activity_dict = dict(history + (forecast if forecast else []))
        if history and history[-1][0] == today:
            activity_dict[today] = history[-1][1]

        return ActivityReport(
            activity=activity_dict,
            start=first_day * 1000 if first_day else None,
            stop=last_day * 1000 if last_day else None,
            today=today * 1000,
            offset=self._offset,
            stats=StatsReport(
                streak_max=StatsEntryStreak(value=streak_max),
                streak_cur=StatsEntryStreak(value=streak_cur),
                pct_days_active=StatsEntryPercentage(value=pdays),
                activity_daily_avg=StatsEntryCards(value=avg_cur),
            ),
        )

    @property
    def _sched_ver(self):
        try:
            if self._col.v3_scheduler(): return 3
        except AttributeError: pass
        try: return self._col.sched_ver()
        except AttributeError: return self._col.schedVer()

    @property
    def _offset(self) -> int:
        if self._sched_ver >= 2:
            return self._col.conf.get("rollover", 4)
        return datetime.datetime.fromtimestamp(self._col.crt).hour

    @property
    def _today(self) -> int:
        return daystart_epoch(self._db, "now", is_timestamp=False, offset=self._offset)

    def _get_time_limits(self, limhist=None, limfcst=None):
        conf = self._config["synced"]
        history_start = self._days_from_today(-limhist) if limhist is not None else self._get_conf_history_limit(conf["limhist"], conf["limdate"])
        forecast_stop = self._days_from_today(limfcst) if limfcst is not None else self._get_conf_forecast_limit(conf["limfcst"])
        return (history_start, forecast_stop)

    def _get_conf_history_limit(self, limit_days, limit_date):
        if not limit_days and not limit_date: return None
        limit_days_date = self._days_from_today(-limit_days) if limit_days else 0
        limit_date = daystart_epoch(self._db, str(limit_date)) if limit_date else 0
        creation_time = getattr(self._col, "crt", None)
        if not limit_date or not creation_time or limit_date == daystart_epoch(self._db, creation_time):
            limit_date = 0
        return max(limit_days_date, limit_date) or None

    def _get_conf_forecast_limit(self, limit_days):
        return self._days_from_today(limit_days or MAX_FORECAST_DAYS)

    def _days_from_today(self, days):
        return self._today + 86400 * days

    def _valid_decks(self, excluded):
        deck_manager = self._col.decks
        all_excluded = []
        for did in excluded:
            try: all_excluded.extend([d[1] for d in deck_manager.children(did)])
            except NotFoundError: continue
        all_excluded.extend(excluded)
        return [d["id"] for d in self._col.decks.all() if d["id"] not in all_excluded]

    def _did_limit(self, current_deck_only):
        excluded_dids = self._config["synced"]["limdecks"]
        if not current_deck_only:
            dids = self._valid_decks(excluded_dids) if excluded_dids else [d["id"] for d in self._col.decks.all()]
        else:
            dids = self.__get_active_deck_ids()
        return ids2str(dids)

    def _revlog_limit(self, current_deck_only):
        excluded_dids = self._config["synced"]["limdecks"]
        ignore_deleted = self._config["synced"]["limcdel"]
        if not current_deck_only:
            if excluded_dids: return "cid IN (SELECT id FROM cards WHERE did IN %s)" % ids2str(self._valid_decks(excluded_dids))
            elif ignore_deleted: return "cid IN (SELECT id FROM cards)"
            else: return ""
        else:
            return "cid IN (SELECT id FROM cards WHERE did IN %s)" % ids2str(self.__get_active_deck_ids())

    def __get_active_deck_ids(self):
        deck_manager = self._col.decks
        try: selected_deck = deck_manager.get_current_id()
        except AttributeError: selected_deck = deck_manager.selected()
        return deck_manager.deck_and_child_ids(selected_deck)

    @property
    def _ignore_rescheduled_entries(self):
        return self._config["synced"]["limresched"]

    def _cards_due(self, start=None, stop=None, current_deck_only=False):
        lim = ""
        if start is not None: lim += " AND day >= {}".format(start)
        if stop is not None: lim += " AND day < {}".format(stop)
        cmd = "SELECT STRFTIME('%s', 'now', '-{} hours', 'localtime', 'start of day') + (due - ?) * 86400 AS day, -COUNT(), due FROM cards WHERE did IN {} AND queue IN (2,3) {} GROUP BY day ORDER BY day".format(self._offset, self._did_limit(current_deck_only), lim)
        res = self._db.all(cmd, self._col.sched.today)
        return [i[:-1] for i in res]

    def _cards_done_reviews(self, start=None, current_deck_only=False):
        offset = self._offset * 3600
        lims = []
        if start is not None: lims.append("day >= {}".format(start))
        if self._ignore_rescheduled_entries: lims.append("ease >= 1")
        deck_limit = self._revlog_limit(current_deck_only)
        if deck_limit: lims.append(deck_limit)
        lim = "WHERE " + " AND ".join(lims) if lims else ""
        cmd = "SELECT CAST(STRFTIME('%s', id / 1000 - {}, 'unixepoch', 'localtime', 'start of day') AS int) AS day, COUNT() FROM revlog {} GROUP BY day ORDER BY day".format(offset, lim)
        return self._db.all(cmd)

    def _cards_done_added(self, start=None, current_deck_only=False):
        offset = self._offset * 3600
        lims = []
        if start is not None: lims.append("id >= {}".format(start * 1000))
        excluded_dids = self._config["synced"]["limdecks"]
        if not current_deck_only:
            if excluded_dids: lims.append("did IN %s" % ids2str(self._valid_decks(excluded_dids)))
        else:
            lims.append("did IN %s" % ids2str(self.__get_active_deck_ids()))
        lim = "WHERE " + " AND ".join(lims) if lims else ""
        cmd = "SELECT CAST(STRFTIME('%s', id / 1000 - {}, 'unixepoch', 'localtime', 'start of day') AS int) AS day, COUNT() FROM cards {} GROUP BY day ORDER BY day".format(offset, lim)
        return self._db.all(cmd)
