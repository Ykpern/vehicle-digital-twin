"""Run a multi-step vehicle state simulation, aggregate energy and distance, and compute braking and acceleration state transitions."""
from app import Twin

def run(data):
    model = Twin(data.get('mass_kg', 1500))
    trace = []
    for event in data['events']:
        state = model.step(event['acceleration'], event['seconds'])
        trace.append({**state, 'requested_acceleration': event['acceleration'], 'mode': 'braking' if event['acceleration'] < 0 else 'accelerating' if event['acceleration'] > 0 else 'coasting'})
    return {'trace': trace, 'distance_m': model.distance, 'energy_kwh': round(model.energy / 3600000, 6), 'peak_speed_ms': max((r['speed_ms'] for r in trace), default=0), 'braking_steps': sum((r['mode'] == 'braking' for r in trace))}
