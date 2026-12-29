# SAEngine: Structural Analysis Engine
# Copyright (C) 2026 SAEngine contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""BOQ's JSON-RPC methods (registered by :mod:`saengine.rpc.host`).

- ``boq/compute`` ``{bimText, objectsText, materialsText, projectRoot?}`` -> the bill of
  quantities (``projectRoot``: where the plumbing tanks' last designs give their bars)
- ``boq/cost`` ``{boqText, ratesText?, carbonText?}`` -> the bill priced by the schedule of rates
  with its embodied carbon (``{costing, sampleRates}``; the shipped sample and factors when not
  given); ``boq/templates`` ``{}`` -> ``{rates, carbon}``, the texts the project's files start
  from; ``boq/exportXlsx`` ``{path, boqText, ratesText?, carbonText?, title?}`` -> the bill, its
  costing and carbon written to ``path`` (``{path, sheets, total, carbonTotal}``)
- ``boq/compute`` also takes ``substructureText?`` and ``settingsText?``: the foundations of
  9 Substructure and the ground level
- ``office/schedule`` ``{projectRoot, start?}`` -> the 4D programme generated and written
  (``10 BOQ/construction-schedule.json``) with the elements' dates
  (:mod:`saengine.boq.construction_schedule`; worker); ``office/reschedule`` ``{text}`` -> an
  edited programme's dates; ``office/exportSchedule`` ``{text, path, format: "csv" | "mspdi"}``;
  ``office/productivityTemplate`` ``{}`` -> the sample productivity rates
- ``office/takeoff`` ``{text}`` -> the takeoff's items measured and its bill lines
  (:mod:`saengine.boq.takeoff`); ``office/calibrate`` ``{a, b, length}`` -> the calibration
- ``office/phaseBill`` ``{projectRoot}`` -> the bill split by phase, ``office/compareOptions``
  ``{projectRoot, options, ratesText?, carbonText?}`` -> design options side by side
  (:mod:`saengine.boq.phasing`; worker)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from saengine.jsonable import finite
from saengine.rpc.common import (
    _pack_guard,
    _panel_json,
    register_components,
    register_drawing_files,
    warm_tanks,
)
from saengine.rpc.shared import _first_line, _read_text


def compute_boq(
    bim_text: str,
    objects_text: str,
    materials_text: str,
    substructure_text: str | None = None,
    settings_text: str | None = None,
    mep_text: str | None = None,
    project_root: str | None = None,
    architecture_text: str | None = None,
) -> dict[str, Any]:
    """The bill of quantities (``10 BOQ/boq.json`` text) of the building model, the
    substructure, the MEP plinths and sleeves, the plumbing (tanks, pipes, fixtures) and the
    architecture (brickwork, plaster, finishes, doors and windows): ``{"text", "notes"}``, or
    ``{"problems"}`` when an input has errors. ``project_root``: where the plumbing tanks' last
    designs are read from (their bars), and the architecture when ``architecture_text`` is not
    given."""
    from saengine.boq import compute_boq_text

    return compute_boq_text(
        bim_text,
        objects_text,
        materials_text,
        substructure_text,
        settings_text,
        mep_text,
        project_root,
        architecture_text,
    )


def cost_boq(
    boq_text: str, rates_text: str | None = None, carbon_text: str | None = None
) -> dict[str, Any]:
    """The bill priced by the schedule of rates, with its embodied carbon
    (``saengine.library.costing``): ``{"costing", "sampleRates"}`` or ``{"problems"}``."""
    from saengine.library.costing import cost_texts

    return cost_texts(boq_text, rates_text, carbon_text)


def boq_templates() -> dict[str, str]:
    """The texts a project's ``10 BOQ/rates.json`` and ``carbon-factors.json`` start from: the
    sample schedule (made-up rates) and the carbon factors shipped."""
    from saengine.library.costing import default_carbon_text, sample_rates_text

    return {"rates": sample_rates_text(), "carbon": default_carbon_text()}


def export_boq_xlsx(
    path: str,
    boq_text: str,
    rates_text: str | None = None,
    carbon_text: str | None = None,
    title: str = "",
    settings_text: str | None = None,
) -> dict[str, Any]:
    """The bill, its costing and embodied carbon written to an Excel workbook
    (``saengine.boq.workbook``); ``settings_text``: the project settings, for the display
    units of the bill (C13; SI without)."""
    from saengine.boq.workbook import write_boq_xlsx_texts

    return write_boq_xlsx_texts(path, boq_text, rates_text, carbon_text, title, settings_text)


def boq_summary(project_root: str) -> dict[str, Any]:
    """Summarize saved BOQ quantities, cost lines, embodied carbon lines, and estimating conventions."""
    from saengine.boq import quantities
    from saengine.library import costing

    root = Path(project_root)
    boq_text = _read_text(root / "10 BOQ/boq.json")
    if not boq_text:
        return {
            "hasBoq": False,
            "items": [],
            "costing": None,
            "conventions": quantities.materials_conventions(),
            "notes": ["10 BOQ/boq.json not found. Run Measure / Update from Building Model first."],
            "problems": [],
        }
    rates_text = _read_text(root / "10 BOQ/rates.json")
    carbon_text = _read_text(root / "10 BOQ/carbon-factors.json")
    try:
        bill = json.loads(boq_text)
        cost_res = costing.cost_texts(boq_text, rates_text, carbon_text)
        return finite(
            {
                "hasBoq": True,
                "items": list(bill.get("items") or []),
                "costing": cost_res.get("costing"),
                "sampleRates": bool(cost_res.get("sampleRates")),
                "conventions": quantities.materials_conventions(),
                "notes": list(bill.get("notes") or []),
                "problems": [],
            }
        )
    except Exception as error:  # noqa: BLE001
        return {"hasBoq": False, "items": [], "costing": None, "problems": [_first_line(error)]}


def boq_bar_schedule(project_root: str) -> dict[str, Any]:
    """Compute the drawing-derived bar bending schedule summary and reconciliation notes."""
    from saengine.boq import schedule

    root = Path(project_root)
    texts = {
        "bim": _read_text(root / "06 BIM/bim.json"),
        "objects": _read_text(root / "04 Objects/objects.json"),
        "materials": _read_text(root / "03 Materials/materials.json"),
        "settings": _read_text(root / "02 Project Settings/project-settings.json"),
        "substructure": _read_text(root / "09 Substructure/substructure.json"),
    }
    try:
        sched, notes = schedule.schedule_of(texts, str(root))
        if sched is None:
            return {"hasSchedule": False, "bars": [], "marks": [], "notes": notes, "problems": []}
        bars_by_dia: dict[float, float] = {}
        marks_out: list[dict[str, Any]] = []
        for mark in getattr(sched, "marks", []):
            d = float(getattr(mark, "dia", 0.0))
            mass = float(getattr(mark, "mass", 0.0))
            bars_by_dia[d] = bars_by_dia.get(d, 0.0) + mass
            marks_out.append(
                {
                    "mark": getattr(mark, "mark", ""),
                    "member": getattr(mark, "member", ""),
                    "kind": getattr(mark, "kind", ""),
                    "diaMm": d,
                    "count": getattr(mark, "count", 0),
                    "cutLengthMm": getattr(mark, "length", 0.0),
                    "massKg": round(mass, 2),
                }
            )
        dia_rows = [{"diaMm": d, "totalKg": round(m, 2)} for d, m in sorted(bars_by_dia.items())]
        return finite(
            {
                "hasSchedule": True,
                "takenNote": schedule.taken_note(sched),
                "byDiameter": dia_rows,
                "marks": marks_out[:500],
                "markCount": len(marks_out),
                "notes": notes,
                "problems": [],
            }
        )
    except Exception as error:  # noqa: BLE001
        return {
            "hasSchedule": False,
            "byDiameter": [],
            "marks": [],
            "notes": [],
            "problems": [_first_line(error)],
        }


def boq_schedule_summary(project_root: str) -> dict[str, Any]:
    """Read `10 BOQ/construction-schedule.json` and evaluate CPM early/late dates and critical path."""
    from saengine.boq import construction_schedule as cs

    root = Path(project_root)
    sched_text = _read_text(root / "10 BOQ/construction-schedule.json")
    if not sched_text:
        return {
            "hasSchedule": False,
            "schedule": None,
            "notes": [
                "10 BOQ/construction-schedule.json not found. Run Generate 4D Programme first."
            ],
            "problems": [],
        }
    try:
        res = cs.reschedule_text(sched_text)
        return finite(
            {"hasSchedule": "schedule" in res, **res, "problems": list(res.get("problems") or [])}
        )
    except Exception as error:  # noqa: BLE001
        return {"hasSchedule": False, "schedule": None, "problems": [_first_line(error)]}


def boq_arch_takeoff(project_root: str) -> dict[str, Any]:
    """Measure architectural masonry, plaster, finishes, doors and windows quantities."""
    from saengine.boq import architecture as boq_arch
    from saengine.boq import quantities
    from saengine.library import architecture as arch_lib
    from saengine.library import costing

    root = Path(project_root)
    bim_text = _read_text(root / "06 BIM/bim.json")
    obj_text = _read_text(root / "04 Objects/objects.json")
    mat_text = _read_text(root / "03 Materials/materials.json")
    arch_text = _read_text(root / arch_lib.ARCHITECTURE_FILE)
    if not arch_text:
        return {
            "hasContent": False,
            "items": [],
            "notes": ["05 Floor Plan/architecture.json not found."],
            "problems": [],
        }
    try:
        arch = arch_lib.parse(arch_text)
        if not boq_arch.has_content(arch):
            return {
                "hasContent": False,
                "items": [],
                "notes": ["Architecture has no walls, rooms, doors or windows yet."],
                "problems": [],
            }
        if not bim_text or not obj_text or not mat_text:
            return {
                "hasContent": True,
                "items": [],
                "notes": [
                    "Generate 06 BIM first to measure architectural takeoff against structural openings."
                ],
                "problems": [],
            }
        res = quantities.compute_boq(
            bim_text,
            obj_text,
            mat_text,
            substructure_text=_read_text(root / "09 Substructure/substructure.json"),
            settings_text=_read_text(root / "02 Project Settings/project-settings.json"),
            project_root=str(root),
            architecture_text=arch_text,
        )
        if not res.get("text"):
            return {
                "hasContent": True,
                "items": [],
                "notes": [],
                "problems": list(res.get("problems") or []),
            }
        bill = json.loads(res["text"])
        arch_items = [
            it
            for it in bill.get("items") or []
            if it.get("group") in ("masonry", "finishes", "furniture")
            or it.get("kind") in costing.ARCHITECTURE_KINDS
        ]
        return finite(
            {
                "hasContent": True,
                "items": arch_items,
                "notes": list(res.get("notes") or []),
                "problems": [],
            }
        )
    except Exception as error:  # noqa: BLE001
        return {"hasContent": False, "items": [], "notes": [], "problems": [_first_line(error)]}


def boq_precast_schedule(project_root: str) -> dict[str, Any]:
    """Precast piece schedule (count, dimensions, concrete, weight, bars, inserts, mould area)."""
    from saengine.design.precast import pieces_of
    from saengine.design.precast_schedule import piece_schedule
    from saengine.library.bim import BuildingModel
    from saengine.library.materials import MaterialLibrary
    from saengine.library.objects import ObjectLibrary

    root = Path(project_root)
    bim_text = _read_text(root / "06 BIM/bim.json")
    obj_text = _read_text(root / "04 Objects/objects.json")
    mat_text = _read_text(root / "03 Materials/materials.json")
    if not bim_text or not obj_text:
        return {
            "items": [],
            "totals": {},
            "notes": ["06 BIM/bim.json and 04 Objects/objects.json are required."],
            "problems": [],
        }
    try:
        building = BuildingModel.model_validate_json(bim_text)
        objects = ObjectLibrary.model_validate_json(obj_text)
        materials = MaterialLibrary.model_validate_json(mat_text) if mat_text else None
        types = {o.id: o for o in objects.objects}
        mat_map = {m.id: m for m in materials.materials} if materials else None
        pieces = pieces_of(building, objects)
        sched = piece_schedule(pieces, types, mat_map)
        notes = (
            []
            if sched.get("items")
            else ["No precast object types or precast members found in 06 BIM."]
        )
        return finite({**sched, "notes": notes, "problems": []})
    except Exception as error:  # noqa: BLE001
        return {"items": [], "totals": {}, "notes": [], "problems": [_first_line(error)]}


def boq_takeoff_summary(project_root: str) -> dict[str, Any]:
    """Read and summarize `10 BOQ/takeoff.json` 2D PDF quantity takeoff items."""
    from saengine.boq import takeoff

    root = Path(project_root)
    text = _read_text(root / "10 BOQ/takeoff.json")
    if not text:
        return {
            "hasTakeoff": False,
            "items": [],
            "notes": ["10 BOQ/takeoff.json not found. Use 2D PDF Takeoff in Office Tools first."],
            "problems": [],
        }
    try:
        res = takeoff.summary(text)
        return finite({"hasTakeoff": True, **res, "problems": list(res.get("problems") or [])})
    except Exception as error:  # noqa: BLE001
        return {"hasTakeoff": False, "items": [], "problems": [_first_line(error)]}


@_pack_guard
def studies_phasing_summary(project_root: str) -> dict[str, Any]:
    """Inspect construction phases, design option sets, and phased BOQ split if available."""
    from saengine.boq import phasing

    root = Path(project_root)
    notes: list[str] = []
    ph_text = _read_text(root / "05 Floor Plan/phasing.json")
    ph = phasing.parse(ph_text)
    if ph_text is None:
        notes.append(
            "05 Floor Plan/phasing.json not found; showing default new-construction phase."
        )

    boq_raw = _read_text(root / "10 BOQ/boq.json")
    phased_bill: dict[str, Any] = {}
    if boq_raw:
        try:
            phased_bill = phasing.phase_bill(json.loads(boq_raw), ph)
        except Exception:  # noqa: BLE001
            phased_bill = {}

    return _panel_json(
        {
            "summary": {
                "phaseCount": len(ph.phases),
                "defaultPhase": ph.defaultPhase,
                "assignedElements": len(ph.elements),
                "optionSets": len(ph.optionSets),
            },
            "phases": [p.model_dump() for p in ph.phases],
            "phasedBill": phased_bill,
            "notes": notes,
        }
    )


def _text(root: str, rel: str) -> str | None:
    try:
        return (Path(root) / rel).read_text(encoding="utf-8")
    except OSError:
        return None


def schedule(args: dict[str, Any]) -> dict[str, Any]:
    from saengine.boq.construction_schedule import generate_for_project

    try:
        return generate_for_project(args["projectRoot"], args.get("start"))
    except ValueError as error:
        return {"problems": [str(error).strip().splitlines()[0]]}


def reschedule(args: dict[str, Any]) -> dict[str, Any]:
    from saengine.boq.construction_schedule import reschedule_text

    return reschedule_text(args["text"])


def export_schedule(args: dict[str, Any]) -> dict[str, Any]:
    from saengine.boq.construction_schedule import export

    try:
        return export(args["text"], args["path"], args.get("format") or "csv")
    except (ValueError, OSError) as error:
        return {"problems": [str(error).strip().splitlines()[0]]}


def productivity_template(args: dict[str, Any]) -> dict[str, Any]:
    from saengine.boq.construction_schedule import sample_productivity_text

    return {"text": sample_productivity_text()}


def takeoff(args: dict[str, Any]) -> dict[str, Any]:
    from saengine.boq.takeoff import summary

    return summary(args["text"])


def calibrate(args: dict[str, Any]) -> dict[str, Any]:
    from saengine.boq.takeoff import calibrate as run

    try:
        return run(args["a"], args["b"], float(args["length"]))
    except (ValueError, TypeError) as error:
        return {"problems": [str(error).strip().splitlines()[0]]}


def phase_bill(args: dict[str, Any]) -> dict[str, Any]:
    from saengine.boq import phasing

    root = args["projectRoot"]
    boq = _text(root, "10 BOQ/boq.json")
    if not boq:
        return {"problems": ["Measure the bill of quantities (10 BOQ) first."]}
    try:
        found = phasing.parse(_text(root, phasing.PHASING_FILE))
    except ValueError as error:
        return {"problems": [str(error).strip().splitlines()[0]]}
    return phasing.phase_bill(json.loads(boq), found)


def compare_options(args: dict[str, Any]) -> dict[str, Any]:
    from saengine.boq.phasing import compare_options as run

    return run(
        args["projectRoot"], list(args.get("options") or []), args.get("ratesText"),
        args.get("carbonText"),
    )  # fmt: skip


def warm() -> None:
    """What the engine imports ahead of the first request."""
    warm_tanks()


def register(server: Any) -> None:
    """Adds BOQ's methods."""
    from saengine.rpc.host import _in_worker, _plain

    register_drawing_files(server)
    register_components(server)

    @server.feature("boq/compute")
    def _compute_boq(params: Any) -> dict[str, Any]:
        args = _plain(params)
        return compute_boq(
            args["bimText"],
            args["objectsText"],
            args["materialsText"],
            args.get("substructureText"),
            args.get("settingsText"),
            args.get("mepText"),
            args.get("projectRoot"),
            args.get("architectureText"),
        )

    @server.feature("boq/cost")
    def _cost_boq(params: Any) -> dict[str, Any]:
        args = _plain(params)
        return cost_boq(args["boqText"], args.get("ratesText"), args.get("carbonText"))

    @server.feature("boq/templates")
    def _boq_templates(params: Any) -> dict[str, Any]:
        return boq_templates()

    @server.feature("boq/exportXlsx")
    @_in_worker
    def _export_boq_xlsx(params: Any) -> dict[str, Any]:
        args = _plain(params)
        return export_boq_xlsx(
            args["path"],
            args["boqText"],
            args.get("ratesText"),
            args.get("carbonText"),
            args.get("title") or "",
            args.get("settingsText"),
        )

    @server.feature("boq/summary")
    def _boq_summary(params: Any) -> dict[str, Any]:
        return boq_summary(_plain(params)["projectRoot"])

    @server.feature("boq/barSchedule")
    @_in_worker
    def _boq_bar_schedule(params: Any) -> dict[str, Any]:
        return boq_bar_schedule(_plain(params)["projectRoot"])

    @server.feature("boq/scheduleSummary")
    def _boq_schedule_summary(params: Any) -> dict[str, Any]:
        return boq_schedule_summary(_plain(params)["projectRoot"])

    @server.feature("boq/archTakeoff")
    @_in_worker
    def _boq_arch_takeoff(params: Any) -> dict[str, Any]:
        return boq_arch_takeoff(_plain(params)["projectRoot"])

    @server.feature("boq/precastSchedule")
    def _boq_precast_schedule(params: Any) -> dict[str, Any]:
        return boq_precast_schedule(_plain(params)["projectRoot"])

    @server.feature("boq/takeoffSummary")
    def _boq_takeoff_summary(params: Any) -> dict[str, Any]:
        return boq_takeoff_summary(_plain(params)["projectRoot"])

    @server.feature("studies/phasingSummary")
    def _studies_phasing_summary(params: Any) -> dict[str, Any]:
        args = _plain(params)
        return studies_phasing_summary(args["projectRoot"])

    @server.feature("office/schedule")
    @_in_worker
    def _office_schedule(params: Any) -> dict[str, Any]:
        return schedule(_plain(params))

    @server.feature("office/reschedule")
    def _office_reschedule(params: Any) -> dict[str, Any]:
        return reschedule(_plain(params))

    @server.feature("office/exportSchedule")
    @_in_worker
    def _office_exportSchedule(params: Any) -> dict[str, Any]:
        return export_schedule(_plain(params))

    @server.feature("office/productivityTemplate")
    def _office_productivityTemplate(params: Any) -> dict[str, Any]:
        return productivity_template(_plain(params))

    @server.feature("office/takeoff")
    def _office_takeoff(params: Any) -> dict[str, Any]:
        return takeoff(_plain(params))

    @server.feature("office/calibrate")
    def _office_calibrate(params: Any) -> dict[str, Any]:
        return calibrate(_plain(params))

    @server.feature("office/phaseBill")
    @_in_worker
    def _office_phaseBill(params: Any) -> dict[str, Any]:
        return phase_bill(_plain(params))

    @server.feature("office/compareOptions")
    @_in_worker
    def _office_compareOptions(params: Any) -> dict[str, Any]:
        return compare_options(_plain(params))
