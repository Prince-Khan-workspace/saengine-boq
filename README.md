# SAEngine BOQ

The engineer measures a bill of quantities from the building model, foundations and services, with a breakdown by element for each item. The bill can be priced with the project's schedule of rates, given embodied carbon factors, and exported to CSV or Excel. Quantities that are not in the model can be measured from PDF drawings.

> **Status: first export, 0.1.0.** This repository holds the code of SAEngine BOQ: its Python modules, its screens, its tests and its program definition; the history of its files comes from [saengine](https://github.com/Prince-Khan-workspace/saengine), at commit `3f2a2610d940`. Exported files are edited there and arrive here with the next export; this repository's own files are described in [AGENTS.md](AGENTS.md).

## Tabs

| Tab | What is on it |
| --- | --- |
| **Takeoff** | Measure / Update, the bill with element breakdowns, estimating rules, the rebar schedule and takeoff from PDF drawings. |
| **Rates** | Schedule of rates, embodied carbon factors and the rate and crew library tools. |
| **Summary** | Totals by group, cost and carbon summaries, reconciliation tools and the construction programme. |
| **Export** | CSV and Excel exports, bill reports and programme export (CSV and XML). |

## What the code already does

These exist in the single app today and move here.

- Measures concrete, masonry, reinforcement, formwork, structural steel and other items from the building model, with a breakdown by element. ([quantities.py](https://github.com/Prince-Khan-workspace/saengine/blob/beta/python/src/saengine/boq/quantities.py))
- Shows the bill in groups with totals and expandable breakdowns, and tells when its sources have changed since it was measured. ([boqEditor.ts](https://github.com/Prince-Khan-workspace/saengine/blob/beta/workbench/src/vs/workbench/contrib/saengineBoq/browser/boqEditor.ts))
- Prices the bill with the project's schedule of rates and works out embodied carbon; the only schedule shipped is a sample with made-up rates. ([costing.py](https://github.com/Prince-Khan-workspace/saengine/blob/beta/python/src/saengine/boq/costing.py))
- Edits the rates and carbon factors as forms. ([ratesEditor.ts](https://github.com/Prince-Khan-workspace/saengine/blob/beta/workbench/src/vs/workbench/contrib/saengineBoq/browser/ratesEditor.ts))
- Takes reinforcement from the detailed bars for every element the drawings detail, and uses estimating rules for the rest. ([schedule.py](https://github.com/Prince-Khan-workspace/saengine/blob/beta/python/src/saengine/boq/schedule.py))
- Turns lengths, areas and counts measured on calibrated PDF drawings into bill items. ([takeoff.py](https://github.com/Prince-Khan-workspace/saengine/blob/beta/python/src/saengine/boq/takeoff.py))
- Generates a construction programme linked to building elements, with durations from the bill and productivity rates; the shipped productivity data is a made-up sample. ([construction_schedule.py](https://github.com/Prince-Khan-workspace/saengine/blob/beta/python/src/saengine/boq/construction_schedule.py))
- Writes an Excel workbook with the bill, costing, embodied carbon and schedule of rates, using formulas for the amounts. ([workbook.py](https://github.com/Prince-Khan-workspace/saengine/blob/beta/python/src/saengine/boq/workbook.py))
- Measures brickwork, plaster, room finishes, doors, windows, curtain walls, roof coverings, ramps and railings from the architecture. ([architecture.py](https://github.com/Prince-Khan-workspace/saengine/blob/beta/python/src/saengine/boq/architecture.py))

## Project files

**Edits or publishes**

- 10 BOQ/boq.json: the measured bill, read by the report
- 10 BOQ/rates.json and 10 BOQ/carbon-factors.json
- 10 BOQ/takeoff.json: measurements from PDF drawings
- 10 BOQ/construction-schedule.json and 10 BOQ/productivity.json
- 11 Exports/boq.csv and 11 Exports/boq.xlsx

**Reads, never edits**

| What | From |
| --- | --- |
| Building model (06 BIM/bim.json) | [SAEngine 3D BIM](https://github.com/Prince-Khan-workspace/saengine-bim) |
| Object types (04 Objects/objects.json), and materials and mixes (03 Materials/materials.json) | [SAEngine Libraries](https://github.com/Prince-Khan-workspace/saengine-libraries) |
| Architecture: walls, rooms, doors, windows, finishes (05 Floor Plan/architecture.json) | [SAEngine Floor Plan](https://github.com/Prince-Khan-workspace/saengine-floorplan) |
| Foundations, retaining walls and excavations (09 Substructure/substructure.json) | [SAEngine Substructure](https://github.com/Prince-Khan-workspace/saengine-substructure) |
| Wall, lintel, precast and special-structure design data, today computed by calling the design code | [SAEngine FEM](https://github.com/Prince-Khan-workspace/saengine-fem) |
| Detailed bars and the bar bending schedule, today computed by calling the detailing | [SAEngine Drawings](https://github.com/Prince-Khan-workspace/saengine-drawings) |
| Shafts and openings (07 MEP/mep.json) | [SAEngine Coordination](https://github.com/Prince-Khan-workspace/saengine-coordination) |
| Water tanks, pipes, fixtures and gas piping | [SAEngine Plumbing](https://github.com/Prince-Khan-workspace/saengine-plumbing) |
| Ducts and plant (the hvac section of 07 MEP/mep.json) | [SAEngine HVAC](https://github.com/Prince-Khan-workspace/saengine-hvac) |
| Electrical items | [SAEngine Electrical](https://github.com/Prince-Khan-workspace/saengine-electrical) |
| Fire protection items | [SAEngine Fire](https://github.com/Prince-Khan-workspace/saengine-fire) |
| Site terrain for cut and fill (01 Soil Report/terrain.json) | [SAEngine Soil](https://github.com/Prince-Khan-workspace/saengine-soil) |
| Code pack, estimating values and construction cycle (02 Project Settings/project-settings.json) | [SAEngine Codes](https://github.com/Prince-Khan-workspace/saengine-codes) |

## The work, in order

1. Define one schema for a published quantity list, so Plumbing, HVAC, Electrical and Fire each write their own quantities and this program adds them.
2. Define the published bar bending schedule with Drawings, and replace the call to the detailing in boq/schedule.py.
3. Split boq/quantities.py so that measuring uses core geometry and published results only; 21 of the 30 imports start there.
4. Move the PDF takeoff and construction programme out of the Office Tools editor into this program's own tabs.
5. Move the shared document form (jsonDocumentEditor, schemaForm, libraryEditorInput), imported from saengineLibrary in 4 lines, into [SAEngine Shell](https://github.com/Prince-Khan-workspace/saengine-shell).
6. Create the repository with file history, pin [SAEngine Core](https://github.com/Prince-Khan-workspace/saengine-core) and [SAEngine Shell](https://github.com/Prince-Khan-workspace/saengine-shell) versions, and build the installer.

## Done when

- [ ] scripts/ci/check_imports.py reports no import from boq or the boq_* files into another program.
- [ ] The installed program opens the Sample Frame and measures the bill with no other SAEngine program installed.
- [ ] The Sample Frame gives the same quantities as the single app.
- [ ] When another program's published result is missing or older than the model, the bill names it.

## What has to be untangled first

30 imports in this program's code reach into another program today.

| With | Imports | Repair |
| --- | ---: | --- |
| [SAEngine FEM](https://github.com/Prince-Khan-workspace/saengine-fem) | 13 | Eleven are in boq/quantities.py. Move the geometry and piece measurement helpers (precast, composite slab, joists, lintels, membranes) into the core, and read wall and special-structure design results from the project. |
| [SAEngine Drawings](https://github.com/Prince-Khan-workspace/saengine-drawings) | 4 | Read the bar bending schedule as a published result instead of running the detailing (2 imports); take clause references from saengine.codes.citations in the core (2 imports). |
| [SAEngine Hub](https://github.com/Prince-Khan-workspace/saengine-hub) | 3 | Move the bill parser used by costing and the workbook (pipeline.run_all) into this program. The detailing inputs taken from pipeline.drawings are no longer needed once the bar bending schedule is published. |
| [SAEngine Plumbing](https://github.com/Prince-Khan-workspace/saengine-plumbing) | 3 | Read a published quantity list from Plumbing instead of calling its report and tank design. |
| [SAEngine Coordination](https://github.com/Prince-Khan-workspace/saengine-coordination) | 2 | Move the room and route geometry into the core and read the services from the project. |
| [SAEngine Fire](https://github.com/Prince-Khan-workspace/saengine-fire) | 2 | Read a published quantity list from Fire instead of importing fire.boq and fire.report. |
| [SAEngine Electrical](https://github.com/Prince-Khan-workspace/saengine-electrical) | 1 | Read a published quantity list from Electrical instead of importing electrical.report. |
| [SAEngine Soil](https://github.com/Prince-Khan-workspace/saengine-soil) | 1 | Move the terrain model into the core and read the site terrain from the project. |
| [SAEngine Substructure](https://github.com/Prince-Khan-workspace/saengine-substructure) | 1 | Move the test of which file holds the footings (substructure.handover) into the core. |

<details>
<summary>Code that moves in</summary>

| Path in the single app | What |
| --- | --- |
| [`python/src/saengine/boq`](https://github.com/Prince-Khan-workspace/saengine/tree/beta/python/src/saengine/boq) | Measurement, costing, carbon, takeoff, programme and workbook |
| [`python/src/saengine/features`](https://github.com/Prince-Khan-workspace/saengine/tree/beta/python/src/saengine/features) | Only the files named boq_* |
| [`workbench/src/vs/workbench/contrib/saengineBoq`](https://github.com/Prince-Khan-workspace/saengine/tree/beta/workbench/src/vs/workbench/contrib/saengineBoq) | The bill editor, rates editor, data panels and exports |
| [`workbench/src/vs/workbench/contrib/saengineOffice`](https://github.com/Prince-Khan-workspace/saengine/tree/beta/workbench/src/vs/workbench/contrib/saengineOffice) | Only the PDF Takeoff and 4D Programme tabs of the Office Tools editor |
| [`python/tests`](https://github.com/Prince-Khan-workspace/saengine/tree/beta/python/tests) | Only the test_boq* files and the bill parts of test_l11_office_tools.py |

</details>

## Not here

- Mixes and materials: in [SAEngine Libraries](https://github.com/Prince-Khan-workspace/saengine-libraries)
- Bar detailing, bar marks and the bar bending schedule: in [SAEngine Drawings](https://github.com/Prince-Khan-workspace/saengine-drawings)
- Cost optimisation of member sections: in [SAEngine FEM](https://github.com/Prince-Khan-workspace/saengine-fem)
- Building model editing and playing the programme on the 3D model: in [SAEngine 3D BIM](https://github.com/Prince-Khan-workspace/saengine-bim)
- The design report chapter that prints the bill: in [SAEngine Drawings](https://github.com/Prince-Khan-workspace/saengine-drawings)

## The suite

| | |
| --- | --- |
| Shared | [Core](https://github.com/Prince-Khan-workspace/saengine-core) · [Shell](https://github.com/Prince-Khan-workspace/saengine-shell) |
| Hub | [Hub](https://github.com/Prince-Khan-workspace/saengine-hub) |
| Setup | [Soil](https://github.com/Prince-Khan-workspace/saengine-soil) · [Codes](https://github.com/Prince-Khan-workspace/saengine-codes) · [Libraries](https://github.com/Prince-Khan-workspace/saengine-libraries) |
| Modeling | [Floor Plan](https://github.com/Prince-Khan-workspace/saengine-floorplan) · [3D BIM](https://github.com/Prince-Khan-workspace/saengine-bim) |
| MEP | [Plumbing](https://github.com/Prince-Khan-workspace/saengine-plumbing) · [HVAC](https://github.com/Prince-Khan-workspace/saengine-hvac) · [Electrical](https://github.com/Prince-Khan-workspace/saengine-electrical) · [Fire](https://github.com/Prince-Khan-workspace/saengine-fire) · [Coordination](https://github.com/Prince-Khan-workspace/saengine-coordination) |
| Analysis | [FEM](https://github.com/Prince-Khan-workspace/saengine-fem) · [Substructure](https://github.com/Prince-Khan-workspace/saengine-substructure) |
| Deliverables | **BOQ** · [Drawings](https://github.com/Prince-Khan-workspace/saengine-drawings) |

The programs install and run separately. They work on the same project folder.

## Licence

AGPL-3.0. See [LICENSE](LICENSE).
