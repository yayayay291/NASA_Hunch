# NASA HUNCH Lunar Sleep-Shift Tool
## Shared Data Contract

Version: 1.0
Owners: Khushi Singla and Pranavi

## Purpose

This document defines the information exchanged between
the scheduling engine, database, biometric sensors,
AI model, and user interface.

All components must use these field names and formats.

---

# 1. Astronaut Profiles

Each astronaut must have a unique profile.

| Field | Data Type | Description | Example |
|---|---|---|---|
| crew_id | String | Unique astronaut ID | CREW001 |
| name | String | Astronaut name | Astronaut A |
| preferred_sleep_time | String | Preferred bedtime (HH:MM) | 22:00 |
| preferred_wake_time | String | Preferred wake time (HH:MM) | 06:30 |
| ideal_sleep_hours | Float | Individual sleep requirement | 8.5 |
| nap_preference | Boolean | Whether naps are preferred | true |

Rules:
- crew_id must be unique.
- Sleep times use 24-hour HH:MM format.
- ideal_sleep_hours must be greater than zero.
- nap_preference must be true or false.

---

# 2. Sleep Records

Each sleep record belongs to an astronaut.

| Field | Data Type | Description | Example |
|---|---|---|---|
| record_id | String | Unique record ID | SLEEP001 |
| crew_id | String | Astronaut ID | CREW001 |
| planned_sleep_start | String | Planned bedtime | 2027-02-10T22:00:00Z |
| actual_sleep_start | String | Actual sleep start | 2027-02-10T22:20:00Z |
| planned_sleep_end | String | Planned wake time | 2027-02-11T06:30:00Z |
| actual_sleep_end | String | Actual wake time | 2027-02-11T06:10:00Z |
| sleep_duration_hours | Float | Estimated actual sleep | 7.83 |
| sleep_quality | Integer | Self-reported sleep quality | 7 |

Rules:
- Timestamps use ISO 8601 UTC format.
- sleep_duration_hours cannot be negative.
- sleep_quality must be between 1 and 10.
- Missing actual measurements must be marked as missing.

---

# 3. Mission Events

Each event represents an operational requirement.

| Field | Data Type | Description | Example |
|---|---|---|---|
| event_id | String | Unique event ID | EVA001 |
| event_type | String | Type of operation | EVA |
| start_time | String | Event start | 2027-02-11T07:00:00Z |
| end_time | String | Event end | 2027-02-11T11:00:00Z |
| priority | String | Operational priority | high |
| required_crew | List[String] | Assigned astronauts | ["CREW001"] |

Rules:
- Event end must occur after event start.
- Every assigned astronaut must exist in the database.
- Priority must be low, medium, or high.
- All event times use UTC.

---

# 4. Biometric Measurements

Each measurement comes from a sensor or simulator.

| Field | Data Type | Description | Example |
|---|---|---|---|
| crew_id | String | Astronaut ID | CREW001 |
| timestamp | String | Measurement time | 2027-02-11T08:30:00Z |
| sensor_type | String | Measurement type | heart_rate |
| value | Float | Measurement value | 68 |
| unit | String | Measurement unit | bpm |
| quality_flag | String | Measurement quality | valid |
| source | String | Real or simulated | simulated |

Rules:
- source must be real or simulated.
- sensor_type must identify the measurement.
- Every measurement requires a unit.
- Invalid measurements must be flagged.
- Simulated data must never be presented as real data.

---

# 5. Feedback Records

Each feedback record describes a completed schedule.

| Field | Data Type | Description | Example |
|---|---|---|---|
| feedback_id | String | Unique feedback ID | FB001 |
| crew_id | String | Astronaut ID | CREW001 |
| schedule_id | String | Associated schedule | SCH001 |
| adherence | Boolean | Whether schedule was followed | true |
| alertness | Integer | Self-reported alertness | 7 |
| sleep_quality | Integer | Self-reported sleep quality | 8 |
| timestamp | String | Feedback submission time | 2027-02-11T12:00:00Z |

Rules:
- alertness must be between 1 and 10.
- sleep_quality must be between 1 and 10.
- Feedback must reference an existing astronaut.
- Feedback must reference an existing schedule.

---

# 6. General Rules

1. Use consistent field names across all files.
2. Use UTC ISO 8601 timestamps for recorded events.
3. Use 24-hour HH:MM for preferred clock times.
4. Every astronaut has a unique crew_id.
5. Every record must have a valid identifier.
6. Missing values must not be replaced with invented data.
7. Simulated data must be clearly labeled.
8. Data must be validated before entering the database.
9. Private biometric data must not be uploaded to public GitHub.
10. Changes to this contract require agreement from both developers.

---

# 7. Component Responsibilities

Khushi:
- Scheduling engine
- Readiness model
- AI model
- User interface
- Feedback calculations

Pranavi:
- Database
- Raspberry Pi
- Sensor collection
- Biometric processing
- Hardware testing

Shared:
- Data format
- Integration
- Validation
- Documentation