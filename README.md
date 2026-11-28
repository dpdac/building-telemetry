# Building-Telemetry
Out-of-band IoT telemetry and automation platform for one to small multi-unit residential properties. Delivers real-time leak detection with automated main water shutoff, acoustic smoke/CO alarm monitoring, HVAC telemetry, and remote Z-Wave lock management over an isolated cellular network zero tenant Wi-Fi required
# Out-of-Band Building Telemetry & Automated Utility Control

An isolated, cellular-backed IoT telemetry and building automation platform designed for multi-unit residential properties. By decoupling critical building infrastructure from tenant-managed Wi-Fi and local ISP outages, this architecture ensures uninterrupted leak mitigation, life-safety acoustic monitoring, HVAC telemetry, and emergency remote access.

---

## 1. The Operational Problem
Traditional smart-building deployments rely on tenant or building-wide Wi-Fi networks. In multi-unit residential management, that creates three single points of failure:
* **Network Blind Spots:** Tenant router resets, credential changes, or ISP outages take critical leak and freeze sensors offline.
* **Delayed Water Mitigation:** Without an automated actuator on the main or riser supply, a pinhole leak in a vacant or upper-floor unit causes multi-unit drywall and flooring damage before maintenance arrives.
* **After-Hours Lockout Dispatch:** Lost keys or lockouts require physical on-site dispatch for master keys or locksmiths.

## 2. System Architecture
All field sensors communicate locally over **Z-Wave Plus (800-Series / Long Range)** to a local edge controller (**Hubitat Elevation C-8 Pro**). Critical shutoff rules execute 100% locally on the hub with zero cloud dependency, while telemetry, alerts, and remote lock provisioning route out-of-band over a **4G LTE industrial gateway** secured via WireGuard VPN.

```mermaid
flowchart LR
    subgraph Field["Field Layer (Z-Wave Plus / 908.4 MHz)"]
        S1["Water Leak Sensors\n(Risers, Mechanical, Under-Sink)"]
        S2["Acoustic Smoke / CO Listeners\n(UL/ULC Alarm Audio Capture)"]
        S3["Temp & Humidity Sensors\n(Boiler Rooms & Exterior Walls)"]
        A1["Motorized Water Valve Actuator\n(Main / Zone Shutoff)"]
        A2["Smart Commercial Deadbolts\n(Common & Unit Entry)"]
    end

    subgraph Edge["Local Edge Controller (Zero-Cloud Execution)"]
        HUB["Hubitat Elevation C-8 Pro\n(Local Rule Engine & Maker API)"]
    end

    subgraph Backhaul["Out-of-Band Transport"]
        LTE["GL.iNet GL-X300B Collie\n(4G LTE CAT-4 + Hardware Watchdog)"]
        VPN["WireGuard Encrypted Tunnel"]
    end

    subgraph Ops["Property Operations & Alerting"]
        ALERT["SMS / Webhook Dispatch\n(Maintenance & On-Call Techs)"]
        DASH["Telemetry Dashboard & Audit Log"]
    end

    S1 -- "Wet Event (<1s)" --> HUB
    HUB -- "Local Shutoff Trigger" --> A1
    S2 -- "T3 / T4 Cadence Alert" --> HUB
    S3 -- "Freeze Threshold (<4°C)" --> HUB
    HUB <-- "Encrypted Ethernet" --> LTE
    LTE <--> VPN
    VPN --> ALERT
    VPN <--> DASH
    DASH -- "Remote Unlock / Temp PIN" --> HUB
    HUB -- "Z-Wave S2 Authenticated" --> A2
```

---

## 3. Core Capabilities

### A. Automated Leak Detection & Main Water Shutoff
* **Edge-Executed Shutoff:** Water leak sensors placed at water heaters, washing machines, risers, and under sinks trigger a local Hubitat Rule Machine action immediately upon moisture detection.
* **Closed-Loop Verification:** The motorized ball-valve actuator closes the water supply within seconds and confirms valve state (`closed`) back to the operations log.

### B. Code-Compliant Smoke & CO Acoustic Monitoring
* **Non-Invasive Monitoring:** Rather than replacing hardwired, interconnected building fire alarms—which risks violating local fire code or UL/ULC listings—Z-Wave acoustic listeners mount adjacent to existing detectors.
* **Cadence Recognition:** Listeners distinguish between Temporal-3 (smoke) and Temporal-4 (carbon monoxide) alarm patterns, immediately dispatching unit-specific alerts to property management.

### C. Remote Entry & Lockout Recovery
* **Zero-Dispatch Key Recovery:** Property managers can issue time-bound PIN codes or trigger a remote unlock over Z-Wave S2 encryption when a tenant loses keys or contractors require scheduled unit access.
* **Access Audit Trail:** Every PIN entry, manual thumb-turn, and remote unlock event is logged with timestamps for compliance and incident review.

### D. Mechanical & Freeze Telemetry
* **Proactive HVAC Fault Detection:** Temperature and humidity sensors in mechanical rooms and vulnerable perimeter units alert staff if ambient temperatures drop below `4°C` (`39°F`), catching boiler or heat-pump failures before pipes burst.

---

## 4. Hardware Bill of Materials (Reference Stack)

| Layer | Component | Model / Spec | Role |
| :--- | :--- | :--- | :--- |
| **Out-of-Band WAN** | Industrial 4G LTE Gateway | GL.iNet GL-X300B (Collie) | Dedicated cellular backhaul, DIN-rail mountable, built-in hardware watchdog |
| **Edge Controller** | Local Automation Hub | Hubitat Elevation C-8 Pro | Local Z-Wave 800LR rule execution, Maker API webhooks, zero cloud dependency |
| **Water Mitigation** | Valve Actuator & Leak Probes | Zooz Titan ZAC36 + ZSE42 Sensors | High-torque motorized ball-valve shutoff + sub-floor/mechanical leak detection |
| **Life Safety** | Acoustic Alarm Listener | Zooz ZEN55 / Ecolink Firefighter | Listens for UL/ULC smoke & CO siren cadences without modifying hardwired circuits |
| **Access Control** | Commercial Z-Wave Deadbolt | Schlage Connect / Yale Assure (Z-Wave Plus) | S2-encrypted remote lock/unlock and dynamic PIN slot provisioning |
| **Power Continuity** | Mini DC UPS | 12V / 5V LiFePO4 Battery Backup | Keeps LTE gateway and Hubitat online for 8–12+ hours during building power loss |

---

## 5. Repository Structure

```text
building-telemetry/
├── docs/
│   ├── architecture.md       # Network isolation, VLAN/VPN rules, and failover design
│   ├── bom-cost-analysis.md  # Per-building vs. multi-unit ROI breakdown
│   └── sop-lockout-drill.md  # Standard Operating Procedure for remote entry & valve reset
├── configs/
│   ├── hubitat-rules/        # Exported JSON rule logic for leak shutoff & freeze alerts
│   └── webhooks/             # Python / FastAPI payload receiver & alert router
├── lab-logs/
│   └── 01-bench-failover.md  # Lab verification logs (LTE watchdog, shutoff latency tests)
└── README.md
```

---

## 6. Implementation Roadmap
- [x] Define out-of-band cellular + Z-Wave Long Range architecture
- [ ] **Phase 1 — Bench Lab:** Provision GL-X300B LTE gateway with WireGuard tunnel and verify Hubitat C-8 Pro Maker API endpoints
- [ ] **Phase 2 — Closed-Loop Shutoff Test:** Benchmark latency from wet-sensor contact to motorized valve closure and SMS webhook dispatch
- [ ] **Phase 3 — Acoustic & Access Simulation:** Test T3/T4 smoke/CO cadence detection and time-bound PIN provisioning over cellular backhaul
- [ ] **Phase 4 — Triage Integration:** Connect incoming telemetry webhooks to automated maintenance ticket creation
