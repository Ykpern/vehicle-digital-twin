"""Piecewise kinematic and mechanical energy simulation."""

def analyze(data):
    mass=data["mass_kg"]
    if mass<=0: raise ValueError("Mass must be positive")
    speed=position=traction=braking=0.0
    states=[]
    for event in data["events"]:
        acceleration,seconds=event["acceleration"],event["seconds"]
        if seconds<=0: raise ValueError("Invalid time step")
        moving=seconds if acceleration>=0 else min(seconds,speed/(-acceleration))
        next_speed=max(0,speed+acceleration*moving)
        position+=(speed+next_speed)*moving/2
        delta=.5*mass*(next_speed**2-speed**2)
        traction+=max(delta,0)
        braking+=max(-delta,0)
        speed=next_speed
        states.append({"distance_m":round(position,4),"speed_ms":round(speed,4),"kinetic_j":round(.5*mass*speed**2,3)})
    return {"states":states,"traction_j":traction,"braking_j":braking,
            "energy_residual_j":round(traction-braking-.5*mass*speed**2,6)}
