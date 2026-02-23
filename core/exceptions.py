class FreightFlowError(Exception):
    pass


class RoutingError(FreightFlowError):
    pass


class ComplianceError(FreightFlowError):
    pass


class CargoError(FreightFlowError):
    pass


class DocumentError(FreightFlowError):
    pass


class ValidationError(FreightFlowError):
    def __init__(self, field, message):
        self.field = field
        super().__init__(f"{field}: {message}")
