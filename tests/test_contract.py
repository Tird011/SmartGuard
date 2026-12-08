"""Contract v1 is defined three times (worker, backend, dashboard). This test keeps them identical."""
import dataclasses
import os
import re
import sys
import typing

import pytest

from database import db_manager as db
from worker import events, policy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TS = open(os.path.join(ROOT, "frontend", "src", "types.ts"), encoding="utf-8").read()


def ts_fields(name):
    m = re.search(rf"export interface {name} \{{(.*?)\n\}}", TS, re.S)
    assert m, f"types.ts has no interface {name}"
    return {f for f in re.findall(r"^\s+(\w+):", m.group(1), re.M)}


def ts_union(name):
    m = re.search(rf"export type {name} = ([^;]+);", TS)
    assert m, f"types.ts has no type {name}"
    return set(re.findall(r'"([^"]+)"', m.group(1)))


def dc_fields(cls):
    return {f.name for f in dataclasses.fields(cls)}


def test_enum_values_come_from_the_desktop_app():
    assert events.STATUSES == (db.STATUS_PENDING, db.STATUS_AUTO, db.STATUS_MANUAL)
    assert events.METHODS == (db.METHOD_AI, db.METHOD_SCAN, db.METHOD_MANUAL)
    assert events.REVIEW_METHODS == (db.METHOD_SCAN, db.METHOD_MANUAL)
    assert policy.STATUS_VIOLATION == events.RESULT_VIOLATION


def test_typescript_matches_worker():
    assert ts_union("Result") == set(events.RESULTS)
    assert ts_union("Status") == set(events.STATUSES)
    assert ts_union("Method") == set(events.METHODS)
    assert ts_union("Decision") == set(events.DECISIONS)
    assert ts_union("ReviewMethod") == set(events.REVIEW_METHODS)
    assert ts_fields("AlertEvent") == dc_fields(events.AlertEvent)
    assert ts_fields("WorkerStatus") == dc_fields(events.WorkerStatus)
    assert ts_fields("ScanUpdate") == dc_fields(events.ScanUpdate)
    assert ts_fields("CameraInfo") == dc_fields(events.CameraInfoMsg)
    assert set(re.findall(r'type: "([a-z.]+)"; data', TS)) == set(events.FEED_MESSAGES)


def test_pydantic_matches_worker_and_typescript():
    pytest.importorskip("pydantic")
    sys.path.insert(0, os.path.join(ROOT, "backend"))
    from app import schemas as s

    def literal(model, field):
        return set(typing.get_args(model.model_fields[field].annotation)) - {None} or \
            {a for arg in typing.get_args(model.model_fields[field].annotation) for a in typing.get_args(arg)}

    assert set(s.AlertEvent.model_fields) == dc_fields(events.AlertEvent)
    assert set(s.WorkerStatus.model_fields) == dc_fields(events.WorkerStatus)
    assert set(s.ScanUpdate.model_fields) == dc_fields(events.ScanUpdate)
    assert set(s.CameraInfo.model_fields) == dc_fields(events.CameraInfoMsg)
    assert set(s.Record.model_fields) == ts_fields("Record")
    assert set(s.Health.model_fields) == ts_fields("Health")
    assert set(s.ReviewRequest.model_fields) == ts_fields("ReviewRequest")
    assert set(s.Student.model_fields) == ts_fields("Student")
    assert literal(s.AlertEvent, "result") == set(events.RESULTS)
    assert literal(s.WorkerCommand, "type") == set(events.COMMANDS)
    assert set(typing.get_args(s.FeedMessage.model_fields["type"].annotation)) == set(events.FEED_MESSAGES)


def test_a_worker_event_passes_backend_validation():
    pytest.importorskip("pydantic")
    sys.path.insert(0, os.path.join(ROOT, "backend"))
    from app.schemas import AlertEvent, ReviewRequest

    ev = events.AlertEvent(events.RESULT_VIOLATION, policy.V_NO_LANYARD, 0.73, True)
    assert AlertEvent.model_validate(ev.to_dict()).violation_type == "No Lanyard"
    with pytest.raises(ValueError):
        events.AlertEvent("compliant", policy.V_NO_LANYARD, 0.9, True)    # passes are not reported
    with pytest.raises(ValueError):
        ReviewRequest(decision="verified")                                # identity required
    ok = ReviewRequest(decision="verified", method="Manual",
                       student={"student_number": " 04141-24-0013 ", "first_name": "Lea", "last_name": "Garcia"})
    assert ok.student.student_number == "04141-24-0013"
    with pytest.raises(ValueError):
        ReviewRequest(decision="verified", method="Manual",
                      student={"student_number": "x", "first_name": "L3a", "last_name": "Garcia"})
