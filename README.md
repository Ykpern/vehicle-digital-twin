# Vehicle Digital Twin

[![Tests](https://github.com/Ykpern/vehicle-digital-twin/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/vehicle-digital-twin/actions/workflows/tests.yml)

The project represents a vehicle as a simple one-dimensional physical model. Acceleration events update its position, speed and energy so physical bookkeeping can be inspected step by step.

## How it works

The twin replays acceleration and duration events. The independent energy balance integrates a segment's average velocity over its movement time and computes kinetic energy changes as traction or braking. It stops further backward acceleration at zero speed and checks the mechanical energy residual.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/vehicle-digital-twin.git
cd vehicle-digital-twin
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`mass_kg` defines the simulated mass; `events` provides acceleration and seconds for each time interval.

| Field | Shape in the fixture |
| --- | --- |
| `mass_kg` | integer |
| `events` | array (3 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `distance_m` | Core travelled distance | `14.0` |
| `engineering_analysis.traction_j` | Positive kinetic energy change | `8000.0` |
| `engineering_analysis.energy_residual_j` | Energy-balance residual in joules | `0.0` |

The `engineering_analysis` section comes from `energy_balance.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Modify mass without changing acceleration and examine how distance stays related to motion while mechanical energy changes.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`vehicle_dynamics.py`](vehicle_dynamics.py) | Simulate velocity and position. |
| [`twin_simulation.py`](twin_simulation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`energy_balance.py`](energy_balance.py) | Calculate mechanical energy balance. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `energy_balance.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_energy_balance.py`](test_energy_balance.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['energy_residual_j'], 0)
self.assertEqual(report['states'][-1]['speed_ms'], 0)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_vehicle_dynamics.py
python test_twin_simulation.py
python test_server.py
python test_energy_balance.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The model neglects drag, gradients, powertrain losses, tyre behaviour and many real dynamics. It is not an operational digital twin.
