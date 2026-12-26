from vehicle_dynamics import Twin
t = Twin(1000)
r = t.step(2, 2)
assert r['speed_ms'] == 4 and r['distance_m'] == 4 and (r['energy_j'] == 8000)
assert t.step(-8, 1)['speed_ms'] == 0
print('Twin tests passed')
