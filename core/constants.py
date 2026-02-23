from .enums import ContainerSize

# internal dimensions in meters (L x W x H), max payload in kg
CONTAINER_SPECS = {
    ContainerSize.TEU_20: {
        "length": 5.898,
        "width": 2.352,
        "height": 2.393,
        "max_payload_kg": 21770,
        "tare_weight_kg": 2230,
        "cbm": 33.2,
    },
    ContainerSize.FEU_40: {
        "length": 12.032,
        "width": 2.352,
        "height": 2.393,
        "max_payload_kg": 26680,
        "tare_weight_kg": 3750,
        "cbm": 67.7,
    },
    ContainerSize.FEU_40HC: {
        "length": 12.032,
        "width": 2.352,
        "height": 2.698,
        "max_payload_kg": 26460,
        "tare_weight_kg": 3940,
        "cbm": 76.3,
    },
    ContainerSize.TEU_20_REEFER: {
        "length": 5.444,
        "width": 2.294,
        "height": 2.274,
        "max_payload_kg": 21290,
        "tare_weight_kg": 2710,
        "cbm": 28.4,
    },
    ContainerSize.FEU_40_REEFER: {
        "length": 11.561,
        "width": 2.294,
        "height": 2.210,
        "max_payload_kg": 26030,
        "tare_weight_kg": 4370,
        "cbm": 58.7,
    },
}

# volumetric weight divisors by mode (cm³ per kg)
VOLUMETRIC_DIVISOR = {
    "ocean": 1000,
    "air": 6000,
    "truck": 3000,
    "rail": 3000,
}

# max gross weight per transport mode (kg)
MAX_GROSS_WEIGHT = {
    "truck": 44000,
    "rail": 130000,
    "ocean": 30480,   # per container, VGM limit
    "air": 250000,    # depends on aircraft but this is a rough cap
}

EARTH_RADIUS_KM = 6371.0

# average speeds in km/h
AVG_SPEED = {
    "ocean": 25.0,     # ~13.5 knots
    "air": 850.0,
    "truck": 65.0,
    "rail": 50.0,
}

KNOTS_TO_KMH = 1.852

# used for landed cost calculations
DEFAULT_INSURANCE_RATE = 0.003  # 0.3% of cargo value
DEFAULT_CUSTOMS_PROCESSING_FEE = 125.0  # USD flat
