"""Constants for the Indiana Travel Advisory integration."""

DOMAIN = "indiana_travel"

DATA_URL = "https://www.in.gov/ai/dhs/dhs_travel_advisory.txt"

DEFAULT_SCAN_INTERVAL = 15  # minutes
MIN_SCAN_INTERVAL = 5  # minutes
MAX_SCAN_INTERVAL = 60  # minutes

# Travel status levels (ordered by severity)
STATUS_NORMAL = "Normal"
STATUS_ADVISORY = "Advisory"
STATUS_WATCH = "Watch"
STATUS_WARNING = "Warning"

# Map raw status values to normalized values
STATUS_MAP = {
    "No Elevated Status Reported": STATUS_NORMAL,
    "Advisory": STATUS_ADVISORY,
    "Watch": STATUS_WATCH,
    "Warning": STATUS_WARNING,
}

# Severity levels for sorting/comparison (higher = more severe)
STATUS_SEVERITY = {
    STATUS_NORMAL: 0,
    STATUS_ADVISORY: 1,
    STATUS_WATCH: 2,
    STATUS_WARNING: 3,
}

# Icons for each status level
STATUS_ICONS = {
    STATUS_NORMAL: "mdi:car",
    STATUS_ADVISORY: "mdi:car-info",
    STATUS_WATCH: "mdi:car-emergency",
    STATUS_WARNING: "mdi:car-off",
}

# All Indiana counties
INDIANA_COUNTIES = [
    "Adams",
    "Allen",
    "Bartholomew",
    "Benton",
    "Blackford",
    "Boone",
    "Brown",
    "Carroll",
    "Cass",
    "Clark",
    "Clay",
    "Clinton",
    "Crawford",
    "Daviess",
    "DeKalb",
    "Dearborn",
    "Decatur",
    "Delaware",
    "Dubois",
    "Elkhart",
    "Fayette",
    "Floyd",
    "Fountain",
    "Franklin",
    "Fulton",
    "Gibson",
    "Grant",
    "Greene",
    "Hamilton",
    "Hancock",
    "Harrison",
    "Hendricks",
    "Henry",
    "Howard",
    "Huntington",
    "Jackson",
    "Jasper",
    "Jay",
    "Jefferson",
    "Jennings",
    "Johnson",
    "Knox",
    "Kosciusko",
    "LaGrange",
    "LaPorte",
    "Lake",
    "Lawrence",
    "Madison",
    "Marion",
    "Marshall",
    "Martin",
    "Miami",
    "Monroe",
    "Montgomery",
    "Morgan",
    "Newton",
    "Noble",
    "Ohio",
    "Orange",
    "Owen",
    "Parke",
    "Perry",
    "Pike",
    "Porter",
    "Posey",
    "Pulaski",
    "Putnam",
    "Randolph",
    "Ripley",
    "Rush",
    "Scott",
    "Shelby",
    "Spencer",
    "St. Joseph",
    "Starke",
    "Steuben",
    "Sullivan",
    "Switzerland",
    "Tippecanoe",
    "Tipton",
    "Union",
    "Vanderburgh",
    "Vermillion",
    "Vigo",
    "Wabash",
    "Warren",
    "Warrick",
    "Washington",
    "Wayne",
    "Wells",
    "White",
    "Whitley",
]
