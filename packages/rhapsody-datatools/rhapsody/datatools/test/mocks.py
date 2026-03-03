
class MockPerson():
    def __init__(self) -> None:
        self.name = None
        self.address = None


class MockEmployee(MockPerson):
    def __init__(self) -> None:
        super().__init__()
        self.employer = None


class MockAddress():
    def __init__(self) -> None:
        self.address1 = None
        self.city = None
        self.state = None
        self.zipCode = None