from enum import Enum


class TransportMode(Enum):
    OCEAN = "ocean"
    AIR = "air"
    TRUCK = "truck"
    RAIL = "rail"


class CargoType(Enum):
    GENERAL = "general"
    REFRIGERATED = "refrigerated"
    HAZMAT = "hazmat"
    BULK = "bulk"
    LIQUID = "liquid"
    OVERSIZED = "oversized"
    LIVESTOCK = "livestock"


class HazmatClass(Enum):
    EXPLOSIVES = 1
    GASES = 2
    FLAMMABLE_LIQUIDS = 3
    FLAMMABLE_SOLIDS = 4
    OXIDIZERS = 5
    TOXIC = 6
    RADIOACTIVE = 7
    CORROSIVE = 8
    MISC_DANGEROUS = 9


class ContainerSize(Enum):
    TEU_20 = "20ft"
    FEU_40 = "40ft"
    FEU_40HC = "40ft_hc"
    TEU_20_REEFER = "20ft_reefer"
    FEU_40_REEFER = "40ft_reefer"


class Incoterm(Enum):
    EXW = "EXW"
    FCA = "FCA"
    FAS = "FAS"
    FOB = "FOB"
    CFR = "CFR"
    CIF = "CIF"
    CPT = "CPT"
    CIP = "CIP"
    DAP = "DAP"
    DPU = "DPU"
    DDP = "DDP"


class ShipmentStatus(Enum):
    DRAFT = "draft"
    BOOKED = "booked"
    PICKED_UP = "picked_up"
    IN_TRANSIT = "in_transit"
    AT_PORT = "at_port"
    CUSTOMS_HOLD = "customs_hold"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class DocumentType(Enum):
    BILL_OF_LADING = "bol"
    COMMERCIAL_INVOICE = "commercial_invoice"
    PACKING_LIST = "packing_list"
    CUSTOMS_DECLARATION = "customs_declaration"
