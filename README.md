# Vehicle Digital Twin

The project represents a vehicle as a simple one-dimensional physical model. Acceleration events update its position, speed and energy so physical bookkeeping can be inspected step by step.

[![Tests](https://github.com/Ykpern/vehicle-digital-twin/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/vehicle-digital-twin/actions/workflows/tests.yml)

## State update and energy balance

The twin replays acceleration and duration events. The independent energy balance integrates a segment's average velocity over its movement time and computes kinetic energy changes as traction or braking. It stops further backward acceleration at zero speed and checks the mechanical energy residual.

The segment's travel uses average velocity while the energy audit uses the kinetic-energy difference. Stopping at zero speed avoids treating continued braking as backward motion; rolling resistance and real drivetrain losses are not modeled.

### Mechanical energy balance

The independent simulation advances motion under each acceleration event, clamps stopping time and verifies the kinetic-energy balance.

```mermaid
flowchart TD
    A["Initial mass, zero speed and position"] --> B{"Next acceleration interval?"}
    B -->|No| L["Compute energy residual"]
    B -->|Yes| C{"Deceleration?"}
    C -->|Yes| D["Limit movement time to time until stopped"]
    C -->|No| E["Use full interval"]
    D --> F["Calculate nonnegative next speed"]
    E --> F
    F --> G["Integrate distance using mean velocity"]
    F --> H["Calculate kinetic energy difference"]
    H --> I{"Positive energy difference?"}
    I -->|Yes| J["Accumulate traction energy"]
    I -->|No| K["Accumulate braking energy"]
    G --> M["Store state for interval"]
    J --> M
    K --> M
    M --> B
    L --> N["Distance, energy and state trace"]
```

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`vehicle_dynamics.py`](vehicle_dynamics.py) | Simulate velocity and position | `Twin` |
| [`twin_simulation.py`](twin_simulation.py) | Motion and energy trace (scenario orchestration) | `base_run`, `run` |
| [`energy_balance.py`](energy_balance.py) | Calculate mechanical energy balance | `analyze` |

## Accelerate, coast, then brake

A 1,000 kg virtual vehicle accelerates for two seconds, coasts for two and then brakes for one. The scenario travels 14 m; the balance records 8,000 J of traction and a zero mechanical energy residual.

`mass_kg` defines the simulated mass; `events` provides acceleration and seconds for each time interval.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "mass_kg": 1000,
  "events": [
    {
      "acceleration": 2,
      "seconds": 2
    },
    {
      "acceleration": 0,
      "seconds": 2
    },
    {
      "acceleration": -4,
      "seconds": 1
    }
  ]
}
```

| Measurement | Result | Report field |
| --- | --- | --- |
| Core travelled distance | `14.0` | `distance_m` |
| Positive kinetic energy change | `8000.0` | `engineering_analysis.traction_j` |
| Energy-balance residual in joules | `0.0` | `engineering_analysis.energy_residual_j` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/vehicle-digital-twin.git
cd vehicle-digital-twin
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Modify mass without changing acceleration and examine how distance stays related to motion while mechanical energy changes.

## Model assumptions and limits

The model neglects drag, gradients, powertrain losses, tyre behaviour and many real dynamics. It is not an operational digital twin.

## Algorithm verification

[`test_energy_balance.py`](test_energy_balance.py) checks the sample invariants, including:

```python
self.assertEqual(report['energy_residual_j'], 0)
self.assertEqual(report['states'][-1]['speed_ms'], 0)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_vehicle_dynamics.py
python test_twin_simulation.py
python test_server.py
python test_energy_balance.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
