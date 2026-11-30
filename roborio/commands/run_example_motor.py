"""Example Command subclass demonstrating the Commands2 command lifecycle."""

import commands2
from subsystems.example_motor import ExampleMotorSubsystem


class RunExampleMotorCommand(commands2.Command):
    """Spins the ExampleMotorSubsystem at a constant voltage while scheduled."""

    def __init__(self, subsystem: ExampleMotorSubsystem, volts: float) -> None:
        super().__init__()
        self.subsystem = subsystem
        self.volts = volts
        self.addRequirements(subsystem)

    def initialize(self) -> None:
        self.subsystem.set_voltage(self.volts)

    def execute(self) -> None:
        self.subsystem.set_voltage(self.volts)

    def end(self, interrupted: bool) -> None:
        self.subsystem.stop()

    def isFinished(self) -> bool:
        return False
