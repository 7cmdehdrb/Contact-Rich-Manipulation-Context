"""Read-only training-log inspection and isolated production packing replay.

Run with env_isaaclab Python from the workspace root. No simulator is started.
The traceback lacks target bounds, offsets, yaw and RNG state: reconstructed
geometry is explicitly centered, with the reported expanded obstacle radii.
"""
import argparse
import ast
import importlib
import itertools
import json
import math
import random
import sys
import types
from pathlib import Path
from unittest.mock import patch

import torch

ROOT = Path.cwd()
RUN = ROOT / 'logs/TEMP/2026-11-29/inspire_sweep_prof_revision_hard_v0_3_4_ik/2026-11-28_20-34-51'
OUT = Path(__file__).parent
START = [-0.05160277709364891, 0.3433237671852112]
GOAL = [-0.015125300735235214, -0.40799105167388916]
RADII = [0.07690194249153137, 0.07221381366252899, 0.07047098875045776,
         0.07046078890562057, 0.0687614381313324, 0.06418007612228394]
SELECTED = [6, 5, 2, 1, 14, 15]


def modules():
    base = ROOT / 'src/inspire_sweep_baseline/inspire_sweep_baseline'
    for name, path in [('diagnostic_pkg', base), ('diagnostic_pkg.mdp', base/'mdp'),
                       ('diagnostic_pkg.mdp.common', base/'mdp/common')]:
        m = types.ModuleType(name)
        m.__path__ = [str(path)]
        sys.modules[name] = m
    import warp as wp
    wp.config.kernel_cache_dir = str(ROOT/'tmp/warp_circle_reset_diagnosis')
    wp.init()
    # Load the repository's real tensor math without importing simulator APIs.
    for name in ('isaaclab', 'isaaclab.utils'):
        m = types.ModuleType(name)
        m.__path__ = []
        sys.modules[name] = m
    spec = importlib.util.spec_from_file_location('isaaclab.utils.math',
        ROOT/'IsaacLab/source/isaaclab/isaaclab/utils/math.py')
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return importlib.import_module('diagnostic_pkg.mdp.common.prof_revision_layout')


def logs():
    from tensorboard.backend.event_processing.event_accumulator import EventAccumulator
    acc = EventAccumulator(str(RUN), size_guidance={'scalars': 0}).Reload()
    result = {'tags': acc.Tags()['scalars'], 'scalars': {}}
    for tag in acc.Tags()['scalars']:
        events = acc.Scalars(tag)
        vals = [e.value for e in events]
        result['scalars'][tag] = dict(count=len(vals), first_step=events[0].step,
            last_step=events[-1].step, first_wall=events[0].wall_time,
            last_wall=events[-1].wall_time, last=vals[-1],
            last100_mean=sum(vals[-100:])/len(vals[-100:]),
            min=min(vals), max=max(vals), finite=all(math.isfinite(v) for v in vals))
    p = RUN/'model_14400.pt'
    state = torch.load(p, map_location='cpu', weights_only=False)
    tensors = []
    def visit(x):
        if torch.is_tensor(x):
            tensors.append(x)
        elif isinstance(x, dict):
            for v in x.values(): visit(v)
        elif isinstance(x, (list, tuple)):
            for v in x: visit(v)
    visit(state)
    result['checkpoint'] = dict(name=p.name, keys=list(state), iter=state.get('iter'),
        tensors=len(tensors), finite=all(bool(torch.isfinite(v).all()) for v in tensors))
    (OUT/'log_summary.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))


def replay(device, n, target_radius, cell_size=.005):
    mod = modules()
    bounds = torch.tensor([[-.03, -.03, 0.], [.03, .03, .1]], device=device).repeat(n, 17, 1, 1)
    bounds[:, 0, 0, :2], bounds[:, 0, 1, :2] = -target_radius, target_radius
    for object_id, radius in zip(SELECTED, RADII):
        half = (radius-.01)/math.sqrt(2)
        bounds[:, object_id, 0, :2], bounds[:, object_id, 1, :2] = -half, half
    layout = mod.ProfRevisionWideLayout(bounds, torch.full((n, 17), 1.05, device=device), cell_size=cell_size)
    start = torch.tensor(START, device=device).expand(n, -1)
    goal = torch.tensor(GOAL, device=device).expand(n, -1)
    layout.sample_commands = lambda *a, **kw: (start, goal)
    generator = torch.Generator(device=device).manual_seed(42)
    draws = torch.rand(n, 6, 4, device=device, generator=generator)
    priorities = torch.ones(n, 16, device=device)
    priorities[:, torch.tensor(SELECTED, device=device)-1] = torch.arange(6, device=device)/10
    counts = torch.full((n,), 6, device=device, dtype=torch.long)
    with patch.object(torch, 'rand', side_effect=[priorities, draws]), patch.object(torch, 'randint', return_value=counts):
        try:
            output = layout.sample(torch.arange(n, device=device), generator)
        except RuntimeError as e:
            assert str(e).startswith('Circle reset has no certified free cell:')
            failure = ast.literal_eval(str(e).split(': ', 1)[1])
            failed_ids = failure['env_ids']
            print('REPRODUCED:', str(e)[:300])
        else:
            failed_ids = []
            print('All placements succeeded')
    # This default invocation is the regression signal; variants explore fixes.
    if cell_size == .005 and target_radius == .04:
        assert failed_ids, 'Expected the reported packing exception'
    red = layout.approach_and_lane_distance(layout.cells, start, goal)
    radii = torch.tensor(RADII, device=device).expand(n, -1)
    tr = torch.full((n,), target_radius+.01, device=device)
    summary = dict(device=device, n=n, target_radius=target_radius,
                   cell_size=cell_size, failed=len(failed_ids), max_retries=layout.last_retries)
    passed_ids = sorted(set(range(n))-set(failed_ids))
    if passed_ids:
        row = passed_ids[0]
        layout.sample_commands = lambda *a, **kw: (start[row:row+1], goal[row:row+1])
        with patch.object(torch, 'rand', side_effect=[priorities[row:row+1], draws[row:row+1]]), patch.object(torch, 'randint', return_value=counts[row:row+1]):
            output = layout.sample(torch.tensor([row], device=device), generator)
        summary['successful_centers'] = output[0][0, SELECTED, :2].tolist()
        summary['successful_draws'] = draws[row].tolist()
    print('REPLAY_SUMMARY', json.dumps(summary))
    ranges = []
    for r in RADII:
        valid = ((layout.boundary >= r+layout.cell_margin) &
                 (red[0] >= target_radius+.01+r+layout.cell_margin))
        cells = layout.cells[valid]
        ranges.append([*(cells.amin(0)-layout.cell_size/2).tolist(),
                       *(cells.amax(0)+layout.cell_size/2).tolist()])
    # Necessary condition only: relax every legal region to its bounding box,
    # then enumerate every possible ordering of the six centers along Y.
    gaps = []
    for order in itertools.permutations(range(6)):
        needed = 0.
        for a,b in zip(order, order[1:]):
            dx = max(abs(ranges[a][0]-ranges[b][2]), abs(ranges[a][2]-ranges[b][0]))
            needed += math.sqrt(max(0., (RADII[a]+RADII[b])**2-dx**2))
        available = ranges[order[-1]][3]-ranges[order[0]][1]
        gaps.append(needed-available)
    summary.update(legal_center_bounds=ranges, minimum_vertical_span_deficit=min(gaps))
    print('CAPACITY_BOUND', json.dumps(summary))
    (OUT/f'replay_{device.replace(":", "_")}_{target_radius}_{cell_size}.json').write_text(json.dumps(summary, indent=2))
    return summary


def geometry(device):
    mod = modules()
    rng = random.Random(42)
    kinds, scales = [], []
    for _ in range(17):
        kinds.append([rng.randrange(8) for _ in range(2048)])
        scales.append([rng.uniform(.9, 1.1) for _ in range(2048)])
    radius = .04*scales[0][10]
    comparisons = {str(i): dict(predicted=math.sqrt(2)*.04*scales[i][10]+.01,
        reported=RADII[SELECTED.index(i)]) for i in (1, 2)}
    summary = dict(inferred_target_radius=radius, cylinder_cross_checks=comparisons)
    # Overapproximate ALL continuous feasible centers. Every point is within
    # step/sqrt(2) of a cell center. Relax both 1-Lipschitz distance constraints
    # by that amount, then include the full cell. No original grid margin.
    step = .0005
    x = (torch.arange(800, device=device)+.5)*step-.2
    y = (torch.arange(2000, device=device)+.5)*step-.5
    points = torch.cartesian_prod(x, y)
    boundary = torch.minimum(.2-points[:, 0].abs(), .5-points[:, 1].abs())
    red = mod.ProfRevisionWideLayout.approach_and_lane_distance(points,
        torch.tensor([START], device=device), torch.tensor([GOAL], device=device))[0]
    ranges = []
    relax = step/math.sqrt(2)+1e-6
    for r in RADII:
        p = points[(boundary >= r-relax) & (red >= radius+.01+r-relax)]
        ranges.append([*(p.amin(0)-step/2).tolist(), *(p.amax(0)+step/2).tolist()])
    deficits = []
    for order in itertools.permutations(range(6)):
        needed = 0.
        for a,b in zip(order, order[1:]):
            dx = max(abs(ranges[a][0]-ranges[b][2]), abs(ranges[a][2]-ranges[b][0]))
            needed += math.sqrt(max(0., (RADII[a]+RADII[b])**2-dx**2))
        deficits.append(needed-(ranges[order[-1]][3]-ranges[order[0]][1]))
    summary.update(continuous_legal_center_bounds=ranges,
                   continuous_minimum_vertical_span_deficit=min(deficits))
    print('GEOMETRY', json.dumps(summary, indent=2))
    (OUT/'geometry.json').write_text(json.dumps(summary, indent=2))


def fallback(device, n):
    mod = modules()
    select = importlib.import_module('diagnostic_pkg.mdp.common.stabilize_sweep_layout')._select_test_cells
    radius = json.loads((OUT/'geometry.json').read_text())['inferred_target_radius']
    bounds = torch.tensor([[[-.04, -.04, 0.], [.04, .04, .1]]], device=device).repeat(1,17,1,1)
    layout = mod.ProfRevisionWideLayout(bounds, torch.ones(1,17,device=device), cell_size=.0025)
    red = layout.approach_and_lane_distance(layout.cells, torch.tensor([START],device=device),
        torch.tensor([GOAL],device=device))[0]
    smallest = min(RADII)
    valid = ((layout.boundary >= smallest+layout.cell_margin) &
             (red >= radius+.01+smallest+layout.cell_margin))
    points, boundary, red = layout.cells[valid], layout.boundary[valid], red[valid]
    assert len(points) <= 16000  # Reuse the unmodified cooperative kernel.
    rng = torch.Generator(device=device).manual_seed(42)
    pending = torch.arange(n, device=device)
    centers = torch.zeros(n,6,2,device=device)
    radii = torch.tensor(RADII,device=device)
    attempt_counts = torch.zeros(n,device=device,dtype=torch.long)
    for attempt in range(256):
        draws = torch.rand(len(pending),6,4,device=device,generator=rng)
        result = select(points,boundary,red[None].expand(len(pending),-1).contiguous(),
            torch.full((len(pending),),radius+.01,device=device),
            radii[None].expand(len(pending),-1).contiguous(),
            torch.full((len(pending),),6,device=device,dtype=torch.long),draws,
            layout.cell_margin,layout.cell_size)
        ok = result.complete
        centers[pending[ok]] = points[result.indices[ok]]+(draws[ok,...,1:3]-.5)*layout.cell_size
        attempt_counts[pending[ok]] = attempt+1
        pending = pending[~ok]
        if not len(pending): break
    # Independent scalar geometric check, without calling production distances.
    def distance(p,a,b):
        dx,dy=b[0]-a[0],b[1]-a[1]
        t=min(1.,max(0.,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy)))
        return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
    slack = float('inf')
    for row in centers[attempt_counts>0].tolist():
        for i,p in enumerate(row):
            slack=min(slack,.2-abs(p[0])-RADII[i],.5-abs(p[1])-RADII[i],
                distance(p,START,GOAL)-radius-.01-RADII[i],
                distance(p,START,[.2,START[1]])-radius-.01-RADII[i])
            for j in range(i): slack=min(slack,math.dist(p,row[j])-RADII[i]-RADII[j])
    summary=dict(n=n,unresolved=len(pending),max_attempts=int(attempt_counts.max()),
        mean_attempts=float(attempt_counts.float().mean()),candidate_cells=len(points),
        minimum_geometric_slack_m=slack,centers_example=centers[0].tolist())
    assert not len(pending) and slack>=-1e-6
    (OUT/'fallback.json').write_text(json.dumps(summary,indent=2))
    print('FALLBACK',json.dumps(summary,indent=2))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    fig,axes=plt.subplots(1,2,figsize=(8,8),constrained_layout=True)
    for ax,step,title in zip(axes,[.005,.0025],['5 mm cells: small corner pockets excluded',
                                             '2.5 mm fallback: all six placed safely']):
        grid=mod.ProfRevisionWideLayout(bounds,torch.ones(1,17,device=device),cell_size=step)
        rd=grid.approach_and_lane_distance(grid.cells,torch.tensor([START],device=device),torch.tensor([GOAL],device=device))[0]
        mask=(grid.boundary>=smallest+grid.cell_margin)&(rd>=radius+.01+smallest+grid.cell_margin)
        p=grid.cells[mask].cpu()
        ax.scatter(p[:,0],p[:,1],s=1,c='#b8dfd2',label='Allowed centers, smallest obstacle')
        ax.add_patch(Rectangle((-.2,-.5),.4,1,fill=False,lw=2))
        ax.plot([START[0],GOAL[0]],[START[1],GOAL[1]],c='#d45252',lw=2)
        ax.plot([START[0],.2],[START[1],START[1]],c='#d45252',lw=2)
        ax.add_patch(Circle(START,radius,fc='#f4b94b',alpha=.9))
        ax.scatter(*GOAL,marker='x',s=70,c='#d45252')
        if step==.0025:
            for k,(p,r) in enumerate(zip(summary['centers_example'],RADII)):
                ax.add_patch(Circle(p,r,fill=False,ec='#275b9b',lw=1.5))
                ax.text(*p,str(SELECTED[k]),ha='center',va='center',fontsize=8)
        ax.set(xlim=(-.22,.22),ylim=(-.52,.52),aspect='equal',xlabel='Shelf X (m)',ylabel='Shelf Y (m)',title=title)
        ax.grid(alpha=.15)
    fig.suptitle('Reported start/goal and obstacle radii; inferred target radius 4.291 cm\nCircles include the existing safety clearance',fontsize=11)
    fig.savefig(OUT/'packing_diagnosis.png',dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['logs', 'replay', 'geometry', 'fallback'])
    parser.add_argument('--device', default='cuda:0')
    parser.add_argument('--n', type=int, default=1024)
    parser.add_argument('--target-radius', type=float, default=.04)
    parser.add_argument('--cell-size', type=float, default=.005)
    args = parser.parse_args()
    if args.mode == 'logs': logs()
    elif args.mode == 'geometry': geometry(args.device)
    elif args.mode == 'fallback': fallback(args.device,args.n)
    else: replay(args.device, args.n, args.target_radius, args.cell_size)
