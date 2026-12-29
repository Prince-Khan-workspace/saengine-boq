/*---------------------------------------------------------------------------------------------
 *  Copyright (c) SAEngine contributors. All rights reserved.
 *  Licensed under the AGPL-3.0-only license. See LICENSE in the repository root for license information.
 *--------------------------------------------------------------------------------------------*/

import { URI } from '../../../../base/common/uri.js';
import { CommandsRegistry } from '../../../../platform/commands/common/commands.js';
import { IBoqComputeRequest, IFemSolverService } from '../../../../platform/saengine/common/femSolver.js';
import { resolvePython } from '../../saengineProject/electron-browser/pythonRuntime.js';

/** The bill of quantities of the building model. Internal: the BOQ editor calls it by id. */
CommandsRegistry.registerCommand('saengine.boq.compute', async (accessor, args: IBoqComputeRequest) => {
	const python = resolvePython(accessor);
	return accessor.get(IFemSolverService).computeBoq(python, args);
});

/**
 * The bill priced by the schedule of rates with its embodied carbon (`boq/cost`), the texts the
 * project's rates and carbon factors start from (`boq/templates`), and the bill written to an
 * Excel workbook (`boq/exportXlsx`). Internal: the BOQ editor and its export command call them by id.
 */
CommandsRegistry.registerCommand('saengine.boq.cost', async (accessor, args: { boqText: string; ratesText?: string; carbonText?: string }) => {
	const python = resolvePython(accessor);
	return accessor.get(IFemSolverService).engine(python, 'boq/cost', args);
});

CommandsRegistry.registerCommand('saengine.boq.templates', async accessor => {
	const python = resolvePython(accessor);
	return accessor.get(IFemSolverService).engine(python, 'boq/templates', {});
});

CommandsRegistry.registerCommand('saengine.boq.writeXlsx', async (accessor, target: URI, args: { boqText: string; ratesText?: string; carbonText?: string; title?: string; settingsText?: string }) => {
	const python = resolvePython(accessor);
	return accessor.get(IFemSolverService).engine(python, 'boq/exportXlsx', { ...args, path: target.fsPath });
});
