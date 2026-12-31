#!/usr/bin/env python3
"""Standalone kinematics test - no FreeCAD required"""

import math

p = {
    'A1': (-20.0, 27.0),
    'ang12': -10.0,
    'ang23': -15.0,
    'module': 0.8,
    'z_great': 40, 'z_pinion': 10, 'z_g2': 16, 'z_g3': 20,
    'mesh_clear': 0.06,
    'y_great': 0.0,
    'y_g2': 3.8,
    'y_g3': 7.6,
    'crank_ang': 45.0,
    'crank_r': 5.0,
    'hip': (-38.0, 25.0),
    'lever_pin': (-28.0, 33.0),
    'y_rod': 14.8,
    'y_lever': 11.4,
    'lever_w': 7.0,
}

def gear_positions(p):
    a1 = p['A1']
    d12 = p['module'] * (p['z_great'] + p['z_pinion']) / 2.0 + p['mesh_clear']
    t12 = math.radians(p['ang12'])
    a2 = (a1[0] + d12 * math.cos(t12), a1[1] + d12 * math.sin(t12))
    d23 = p['module'] * (p['z_g2'] + p['z_pinion']) / 2.0 + p['mesh_clear']
    t23 = math.radians(p['ang23'])
    a3 = (a2[0] + d23 * math.cos(t23), a2[1] + d23 * math.sin(t23))
    return a1, a2, a3

a1, a2, a3 = gear_positions(p)
crank_center = a3
crank_r = p['crank_r']
crank_ang0 = math.radians(p['crank_ang'])
hip = p['hip']

ratio_1 = p['z_great'] / p['z_pinion']
ratio_2 = p['z_g2'] / p['z_pinion']

rod_length = math.hypot(p['lever_pin'][0] - (a3[0] + crank_r * math.cos(crank_ang0)),
                        p['lever_pin'][1] - (a3[1] + crank_r * math.sin(crank_ang0)))
lever_length = math.hypot(p['lever_pin'][0] - hip[0], p['lever_pin'][1] - hip[1])

print(f'Rod: {rod_length:.2f}, Lever: {lever_length:.2f}')

def fourbar_solve(crank_angle, crank_center, hip, rod_len, lever_len):
    px = crank_center[0] + crank_r * math.cos(crank_angle)
    py = crank_center[1] + crank_r * math.sin(crank_angle)
    d_hp = math.hypot(px - hip[0], py - hip[1])
    if d_hp > rod_len + lever_len + 1e-6:
        return None, None, None
    ang_hp = math.atan2(py - hip[1], px - hip[0])
    cos_lever = (lever_len**2 + d_hp**2 - rod_len**2) / (2 * lever_len * d_hp)
    cos_lever = max(-1, min(1, cos_lever))
    ang_lever = math.acos(cos_lever)
    init_lever_ang = math.atan2(p['lever_pin'][1] - hip[1], p['lever_pin'][0] - hip[0])
    lever_ang1 = ang_hp + ang_lever
    lever_ang2 = ang_hp - ang_lever
    lever_ang = lever_ang1 if abs(lever_ang1 - init_lever_ang) < abs(lever_ang2 - init_lever_ang) else lever_ang2
    lpx = hip[0] + lever_len * math.cos(lever_ang)
    lpy = hip[1] + lever_len * math.sin(lever_ang)
    return lever_ang, (lpx, lpy), (px, py)

# Test full cycle
print('Full cycle test:')
for f in range(0, 360, 30):
    theta = 2 * math.pi * f / 360
    crank_ang = theta * ratio_1 * ratio_2 + crank_ang0
    lever_ang, lever_pin_pos, crank_pos = fourbar_solve(crank_ang, crank_center, hip, rod_length, lever_length)
    if lever_ang:
        print(f'Frame {f:3d}: theta={math.degrees(theta):5.1f}°, crank={math.degrees(crank_ang):6.1f}°, lever={math.degrees(lever_ang):6.1f}°, pin=({crank_pos[0]:.1f},{crank_pos[1]:.1f})')
    else:
        print(f'Frame {f:3d}: UNREACHABLE')

# Hip sweep range
reachable = []
for f in range(360):
    theta = 2 * math.pi * f / 360
    crank_ang = theta * ratio_1 * ratio_2 + crank_ang0
    res = fourbar_solve(crank_ang, crank_center, hip, rod_length, lever_length)
    if res[0] is not None:
        reachable.append(math.degrees(res[0]))

if reachable:
    print(f'\nHip sweep: {min(reachable):.1f}° to {max(reachable):.1f}° (range: {max(reachable)-min(reachable):.1f}°)')
else:
    print('\nNo reachable positions!')
