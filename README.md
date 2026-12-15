# Indiana Travel Advisory for Home Assistant

[![Open your Home Assistant instance and open this repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=KennyStier&repository=ha-indiana-travel&category=integration)
[![Open your Home Assistant instance and start setting up this integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=indiana_travel)

<img src="https://raw.githubusercontent.com/KennyStier/ha-indiana-travel/master/custom_components/indiana_travel/brand/icon.png" alt="Indiana Travel Advisory" width="80" align="right">

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![AI Coauthored](https://img.shields.io/badge/AI_Coauthored-↗_see_context-58a6ff?style=flat)](https://coauthored.dev/#v:1;o:~Y29hdXRob3JlZC5kZXY;created:2026-01-28;scope:project;intent:prod;traj:stable;ai:code,debug,doc,arch;tools:~Q2xhdWRlIENvZGU;review:ran;confident:arch,security,perf;limits:bugs;env:external;data:none;focus:code,security,edge,perf)

A Home Assistant custom integration that monitors travel advisories from the Indiana Department of Homeland Security.

> **Note:** This is an unofficial integration and is not maintained by or affiliated with the Indiana Department of Homeland Security (IDHS). For official travel advisory information, visit the [IDHS Travel Advisory Map](https://www.in.gov/dhs/travel-advisory-map/minimal/).

## Features

- Monitors travel advisory status for any Indiana county
- Creates sensors showing current travel status (Normal, Advisory, Watch, Warning)
- Automatically updates every 15 minutes
- Shows posted date and severity level as attributes

## Travel Advisory Levels

| Level | Description |
|-------|-------------|
| **Warning** | Travel may be restricted to emergency management workers only |
| **Watch** | Only essential travel is recommended |
| **Advisory** | Routine travel or activities may be restricted |
| **Normal** | No travel restrictions |

## Installation

### HACS (Recommended)

1. Open HACS in Home Assistant
2. Click on "Integrations"
3. Click the three dots menu and select "Custom repositories"
4. Add this repository URL and select "Integration" as the category
5. Install "Indiana Travel Advisory"
6. Restart Home Assistant

### Manual Installation

1. Copy the `custom_components/indiana_travel` folder to your Home Assistant's `custom_components` directory
2. Restart Home Assistant

## Configuration

1. Go to **Settings** > **Devices & Services**
2. Click **Add Integration**
3. Search for "Indiana Travel Advisory"
4. Select the counties you want to monitor
5. Click **Submit**

## Sensors

For each selected county, a sensor is created with:

- **State**: Current travel status (Normal, Advisory, Watch, Warning)
- **Attributes**:
  - `county`: County name
  - `raw_status`: Original status from the data source
  - `posted_date`: When the status was last updated
  - `severity`: Numeric severity (0=Normal, 1=Advisory, 2=Watch, 3=Warning)

## Blueprint

A blueprint is included to automatically change a light's color based on the travel advisory status.

### Blueprint Installation

1. Copy the `blueprints/automation/indiana_travel` folder to your Home Assistant's `blueprints/automation` directory
2. Restart Home Assistant (or reload automations)
3. Go to **Settings** > **Automations & Scenes** > **Blueprints**
4. Find "Indiana Travel Advisory Light" and click **Create Automation**

### Blueprint Options

| Option | Description |
|--------|-------------|
| **Travel Advisory Sensor** | The county sensor to monitor |
| **Light** | The light(s) to control |
| **Only change color when light is on** | If enabled, won't turn on the light automatically |
| **Brightness** | Brightness level (1-100%) |
| **Transition Time** | Fade time in seconds |

### Color Mapping

| Status | Color |
|--------|-------|
| Normal | Warm White (2700K) |
| Advisory | Yellow |
| Watch | Orange |
| Warning | Red |

## Example Automations

### Notify on travel advisory changes

```yaml
automation:
  - alias: "Travel Advisory Alert"
    trigger:
      - platform: state
        entity_id: sensor.indiana_travel_advisory_decatur_county
        not_from:
          - unknown
          - unavailable
        not_to:
          - unknown
          - unavailable
    condition:
      - condition: template
        value_template: "{{ trigger.from_state.state != trigger.to_state.state }}"
    action:
      - service: notify.mobile_app_pixel_7_pro
        data:
          title: "Travel Advisory Update"
          message: "Decatur County is now under {{ states('sensor.indiana_travel_advisory_decatur_county') }}"
```

### Dashboard card example

```yaml
type: entities
title: Indiana Travel Advisory
entities:
  - entity: sensor.indiana_travel_advisory_decatur_county
  - entity: sensor.indiana_travel_advisory_ripley_county
  - entity: sensor.indiana_travel_advisory_bartholomew_county
```

## Data Source

Data is provided by the [Indiana Department of Homeland Security](https://www.in.gov/dhs/travel-advisory-map/) and updated by each county's Emergency Management Agency.

Official IDHS Travel Advisory Map: https://www.in.gov/dhs/travel-advisory-map/minimal/

## Disclaimer

This is an **unofficial** integration and is not maintained by, endorsed by, or affiliated with the Indiana Department of Homeland Security (IDHS) or the State of Indiana. Use at your own discretion.

## License

MIT
