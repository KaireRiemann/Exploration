#!/usr/bin/env python3
"""Plot the saved LiDAR validation run, using the independent scene geometry."""
import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

root = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser()
parser.add_argument('--report', type=Path, default=root/'results/Diff_Exploration/marsim/verification.json')
parser.add_argument('--output', type=Path, default=root/'results/marsim_trajectories.png')
args = parser.parse_args()
report = json.loads(args.report.read_text())
geometry = json.loads((root/'src/Diff_Exploration/bringup/maps/maze4_geometry.json').read_text())
fig = plt.figure(figsize=(12,9),layout='constrained')
grid = fig.add_gridspec(2,2,width_ratios=[1,1.25])
scene,volume,height = fig.add_subplot(grid[:,0]),fig.add_subplot(grid[0,1]),fig.add_subplot(grid[1,1])
for box in geometry['boxes']:
    size,transform = np.array(box['size']),np.array(box['transform'])
    corners = np.array([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]])*size/2
    corners = corners@transform[:3,:3].T+transform[:3,3]
    scene.add_patch(Polygon(corners[:,:2],color='#666d78',alpha=.8))
for i,color in zip(('1','2','3'),('#e14c4c','#22a86d','#377cde')):
    samples = np.array(report['trajectory_samples'][i])
    # Keep the raw report intact; annotate the first runaway pose instead of
    # allowing its 1e17 m coordinate to destroy the scale of the diagnostic plot.
    if len(samples):
        invalid = np.flatnonzero(~np.isfinite(samples).all(axis=1) |
                                (np.abs(samples[:,1])>25) | (np.abs(samples[:,2])>25) |
                                (samples[:,3]<-.5) | (samples[:,3]>5))
        if len(invalid):
            index = invalid[0]
            failure_t = samples[index,0]
            if index:
                scene.annotate('UAV '+i+' invalid pose\nat %.1f s'%failure_t,
                               xy=samples[index-1,1:3],xytext=(0,-35),textcoords='offset points',
                               fontsize=8,color=color,arrowprops={'arrowstyle':'->','color':color})
            samples = samples[:index]
            height.axvline(failure_t,color=color,ls='--',alpha=.7,label='Invalid pose, UAV '+i)
    if len(samples):
        scene.plot(samples[:,1],samples[:,2],color=color,lw=1.5,label='UAV '+i)
        scene.scatter(*samples[0,1:3],color=color,marker='o',s=35)
        scene.scatter(*samples[-1,1:3],color=color,marker='x',s=55)
        height.plot(samples[:,0],samples[:,3],color=color,label='UAV '+i,lw=1.2)
    v = np.array(report['volume_history_m3'][i])
    if len(v): volume.plot(v[:,0],v[:,1],color=color,lw=1,label='UAV '+i)
merged = np.array(report['volume_history_m3']['0'])
if len(merged): volume.plot(merged[:,0],merged[:,1],color='#202735',lw=2,label='Merged map')
scene.set(xlim=(-11,11),ylim=(-21,21),xlabel='x (m)',ylabel='y (m)',title='maze4: actual odometry paths')
scene.set_aspect('equal')
scene.legend(loc='lower left')
volume.set(xlabel='Observation time (s)',ylabel='Known voxel volume (m³)',title='Exploration map growth')
volume.legend()
height.set(xlabel='Observation time (s)',ylabel='Height (m)',title='Vertical initialization and exploration')
for axis in (scene,volume,height): axis.grid(alpha=.15)
finished = report['mission']['all_finish_elapsed_s']
started = report['mission']['start_elapsed_s']
duration = 'n/a' if finished is None or started is None else '%.1f s'%(finished-started)
status = 'PASSED' if report['passed'] else 'INCOMPLETE — upstream planner anomaly'
fig.suptitle('Diff_Exploration · MARSIM Mid360 · 3 perfect drones\n'+status+' | exploration finish: '+duration,fontsize=14)
fig.supxlabel('Ideal tracking, configured 1.5 m/s. Plot omits runaway coordinates after the marked failure; raw data are retained.',fontsize=9)
args.output.parent.mkdir(parents=True,exist_ok=True)
fig.savefig(args.output,dpi=150)
fig.savefig(args.output.with_suffix('.svg'))
print(args.output)
