# HW-08: Dashboard for the monitored application

Needed by: the Day 13 lab (instrument, dashboard, drift, alert).

## Choice

The folder has two dashboard tools. The Day 13 lab uses option B. Option A
is an alternative for a class that wants Grafana.

| Option | Tool |
|---|---|
| A | Grafana with Prometheus (`grafana/`) |
| B | Python dashboard (`python_dashboard/`) |

Both options read the same MQTT messages:

| Item | Choice |
|---|---|
| Topic | `edgeai/<group>/pi/metrics` |
| Payload | `{"seq":12,"ts":1790000000.5,"latency_ms":41.3,"fps":22.8,"confidence":0.84,"cpu_temp_c":58.2,"cpu_percent":71.0,"ram_used_mb":1830.4}` |
| Sender | `metrics_publisher.py`: the class `MetricsPublisher` in the application |
| Alert rule | The mean confidence is below 0.6 |

```
application --MQTT--> broker --+--> dashboard.py --> CSV files + web page      (option B)
                               |
                               +--> mqtt_exporter.py --> Prometheus --> Grafana (option A)
```

## Comparison

| Topic | A: Grafana with Prometheus | B: Python dashboard |
|---|---|---|
| Services on the Raspberry Pi | Prometheus, node exporter, Grafana, `mqtt_exporter.py` | `dashboard.py` |
| Install | `apt` packages and the Grafana repository (internet necessary) | none, `paho-mqtt` is in `~/yolo` |
| Storage | Prometheus database | One CSV file for each day |
| Alert | Rule file of Prometheus | One rule in `dashboard.py` |
| History | Days | 10 minutes on the page, all data in the CSV files |
| Student work in the lab | Add a panel and a rule in a query language | Change Python code |

## Files

| File | Content |
|---|---|
| `metrics_publisher.py` | Sends the metrics. Real system metrics. Simulated model metrics with `--simulate`. |
| `python_dashboard/dashboard.py` | Option B: MQTT to CSV files, web page, alert |
| `python_dashboard/index.html` | The web page of option B: six charts, no library |
| `grafana/install_monitoring.sh` | Option A: installs Prometheus, the node exporter, and Grafana |
| `grafana/mqtt_exporter.py` | Option A: bridge from MQTT to Prometheus |
| `grafana/prometheus.yml` | Option A: three scrape targets, 2 s interval |
| `grafana/alert_rules.yml` | Option A: `LowConfidence`, `DeviceSilent`, `HighTemperature` |
| `grafana/provisioning/` | Option A: data source and dashboard provider of Grafana |
| `grafana/dashboards/edgeai_overview.json` | Option A: dashboard with 12 panels |

## Steps for both options

The broker of `HW-07` must run. Use the environment `~/yolo` of `HW-04`.

### 1. Send metrics

For a first test with no detector:

```bash
source ~/yolo/bin/activate
python3 metrics_publisher.py --group g07 --simulate
```

The system metrics are real. The model metrics are random numbers.

In the Day 8 application, send the real numbers:

```python
from metrics_publisher import MetricsPublisher

publisher = MetricsPublisher("localhost", "g07")
# in the loop, after each inference:
publisher.publish(latency_ms=latency_ms, fps=fps, confidence=best_score)
```

### 2. Simulate a drift event

```bash
python3 metrics_publisher.py --group g07 --simulate --drift-after 60
```

After 60 seconds, the simulated confidence goes from about 0.85 to about
0.45. The alert of each option must fire.

## Option B: Python dashboard

```bash
cd python_dashboard
python3 dashboard.py --group g07
```

Open `http://pi-07.local:8080` on the laptop.

- The page shows six charts of the last 5 minutes and updates each second.
- The bar at the top shows the number of messages, the lost messages, the
  age of the last message, and the alert state. The bar is red during an
  alert and yellow when no message arrived for 5 seconds.
- The folder `metrics_log/` holds one CSV file for each day.
- The terminal prints one line when the alert starts and when it stops.

Options:

| Option | Default | Content |
|---|---|---|
| `--alert-threshold` | 0.6 | The alert is active when the mean confidence is below this value |
| `--alert-window` | 20 | Number of messages for the mean |
| `--http-port` | 8080 | Port of the web page |
| `--log-dir` | `metrics_log` | Folder of the CSV files |

## Option A: Grafana with Prometheus

### A1. Install (one time, on the master card)

```bash
bash grafana/install_monitoring.sh
```

### A2. Start the bridge

```bash
source ~/yolo/bin/activate
python3 grafana/mqtt_exporter.py --group g07
```

Check: `curl http://localhost:9200/metrics | grep edgeai_`.

### A3. Open the tools

| Tool | Address | What you see |
|---|---|---|
| Prometheus targets | `http://pi-07.local:9090/targets` | The jobs `edgeai`, `prometheus`, and `node` are `UP` |
| Prometheus alerts | `http://pi-07.local:9090/alerts` | The three rules and their state |
| Grafana | `http://pi-07.local:3000` | Login `admin` / `admin`. Folder `Edge AI`, dashboard `Edge AI overview`. |

### A4. Work for the students

- Add a panel with the 95th percentile of the latency:
  `quantile_over_time(0.95, edgeai_latency_ms[1m])`.
- Change the threshold of the rule `LowConfidence` in
  `/etc/prometheus/alert_rules.yml`, then
  `sudo systemctl restart prometheus`.

Metric names:

| Metric | Content |
|---|---|
| `edgeai_latency_ms`, `edgeai_fps`, `edgeai_confidence` | Model metrics |
| `edgeai_cpu_temp_celsius`, `edgeai_cpu_percent`, `edgeai_ram_used_mb` | System metrics |
| `edgeai_messages_total`, `edgeai_messages_lost_total` | Message counters |
| `edgeai_last_message_timestamp_seconds` | Time of the newest message |

Each metric has the labels `group` and `device`.
