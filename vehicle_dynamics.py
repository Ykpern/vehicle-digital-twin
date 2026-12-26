class Twin:

    def __init__(self, mass=1500):
        self.mass = mass
        self.speed = 0
        self.distance = 0
        self.energy = 0

    def step(self, accel, dt):
        if dt <= 0:
            raise ValueError('Positive timestep')
        old = self.speed
        self.speed = max(0, old + max(-8, min(4, accel)) * dt)
        self.distance += (old + self.speed) * dt / 2
        self.energy += max(0, 0.5 * self.mass * (self.speed ** 2 - old ** 2))
        return {'speed_ms': self.speed, 'distance_m': self.distance, 'energy_j': self.energy}
if __name__ == '__main__':
    t = Twin()
    for a in [2, 2, 2, 0, -3]:
        print(t.step(a, 1))
