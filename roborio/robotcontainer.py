import commands2
import commands2.button
import constants
from commands.run_example_motor import RunExampleMotorCommand
from subsystems.example_motor import ExampleMotorSubsystem
from wpilib import SendableChooser, SmartDashboard


class RobotContainer:
    """
    This class is where the bulk of the robot should be declared. Since Command-based is a
    "declarative" paradigm, very little robot logic should actually be handled in the :class:`.Robot`
    periodic methods (other than the scheduler calls). Instead, the structure of the robot
    (including subsystems, commands, and trigger mappings) should be declared here.
    """

    def __init__(self) -> None:
        # Driver & operator controllers
        self.driver_controller = commands2.button.CommandXboxController(
            constants.kDriverControllerPort
        )

        # Subsystems
        self.example_motor = ExampleMotorSubsystem()

        # Publish CommandScheduler so students can monitor active commands in SimGUI
        SmartDashboard.putData(
            "CommandScheduler", commands2.CommandScheduler.getInstance()
        )

        # Autonomous routine chooser
        self.auto_chooser: SendableChooser = SendableChooser()
        self.auto_chooser.setDefaultOption("None", None)
        self.auto_chooser.addOption(
            "Spin Example Motor (2s)",
            RunExampleMotorCommand(
                self.example_motor, constants.kExampleRunVoltage
            ).withTimeout(2.0),
        )
        SmartDashboard.putData("Auto Mode", self.auto_chooser)

        # Configure the button bindings
        self.configureButtonBindings()

    def configureButtonBindings(self) -> None:
        """
        Use this method to define your trigger->command mappings.
        """
        # Hold A (Keyboard 0 key 'Z' in SimGUI) to spin forward via Command subclass
        self.driver_controller.a().whileTrue(
            RunExampleMotorCommand(self.example_motor, constants.kExampleRunVoltage)
        )
        # Hold B (Keyboard 0 key 'X' in SimGUI) to spin reverse via inline command factory
        self.driver_controller.b().whileTrue(
            self.example_motor.run_voltage_command(constants.kExampleReverseVoltage)
        )

    def getAutonomousCommand(self) -> commands2.Command | None:
        return self.auto_chooser.getSelected()
