#!/usr/bin/env python3
"""Sample the original maze4 collision surfaces into a standalone LiDAR PCD."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np

root = Path(__file__).resolve().parent.parent
world = ET.parse(root/'src/Diff_Exploration/Communication/multisim_gazebo/worlds/maze4.world').getroot().find('world')
out = root/'src/Diff_Exploration/bringup/maps'
out.mkdir(parents=True, exist_ok=True)

def pose(element):
    x, y, z, r, p, yaw = map(float, element.findtext('pose', '0 0 0 0 0 0').split())
    cr, sr, cp, sp, cy, sy = np.cos(r), np.sin(r), np.cos(p), np.sin(p), np.cos(yaw), np.sin(yaw)
    t = np.eye(4)
    t[:3,:3] = [[cy*cp, cy*sp*sr-sy*cr, cy*sp*cr+sy*sr],
               [sy*cp, sy*sp*sr+cy*cr, sy*sp*cr-cy*sr], [-sp, cp*sr, cp*cr]]
    t[:3,3] = [x, y, z]
    return t

clouds, boxes = [], []
spacing = .05
for model in world.findall('model'):
    for link in model.findall('link'):
        for collision in link.findall('collision'):
            transform = pose(model) @ pose(link) @ pose(collision)
            geometry = collision.find('geometry')
            if geometry.find('box') is not None:
                size = np.array(list(map(float, geometry.findtext('box/size').split())))
                boxes.append({'name': link.get('name'), 'transform': transform.tolist(), 'size': size.tolist()})
                axes = [np.linspace(-s/2, s/2, int(np.ceil(s/spacing))+1) for s in size]
                for normal in range(3):
                    a, b = [i for i in range(3) if i != normal]
                    u, v = np.meshgrid(axes[a], axes[b])
                    for sign in (-1, 1):
                        points = np.zeros((u.size, 3))
                        points[:,a], points[:,b] = u.ravel(), v.ravel()
                        points[:,normal] = sign*size[normal]/2
                        clouds.append(points @ transform[:3,:3].T + transform[:3,3])
            elif geometry.find('plane') is not None:
                # Only the finite floor surrounding the maze is required.
                u, v = np.meshgrid(np.arange(-11,11.001,spacing), np.arange(-21,21.001,spacing))
                clouds.append(np.column_stack([u.ravel(),v.ravel(),np.zeros(u.size)]))
            else:
                raise SystemExit('Unsupported collision geometry: '+ET.tostring(geometry).decode())
points = np.unique(np.round(np.concatenate(clouds), 4), axis=0).astype('<f4')
xyzi = np.column_stack([points, np.ones(len(points), dtype='<f4')]).astype('<f4')
header = ('# .PCD v0.7\nVERSION 0.7\nFIELDS x y z intensity\nSIZE 4 4 4 4\nTYPE F F F F\n'
          'COUNT 1 1 1 1\nWIDTH %d\nHEIGHT 1\nVIEWPOINT 0 0 0 1 0 0 0\nPOINTS %d\nDATA binary\n' % (len(points),len(points)))
with (out/'maze4.pcd').open('wb') as stream:
    stream.write(header.encode())
    stream.write(xyzi.tobytes())
(out/'maze4_geometry.json').write_text(json.dumps({'spacing_m':spacing,'points':len(points),'boxes':boxes},indent=2)+'\n')
print('Generated maze4 LiDAR map: %d points from %d boxes and floor.' % (len(points),len(boxes)))
