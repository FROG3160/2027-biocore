"""Example motor subsystem demonstrating Commands2 + Phoenix 6 + simulation telemetry."""

import commands2
import constants
import wpilib
from phoenix6.configs import (
    CurrentLimitsConfigs,
    MotorOutputConfigs,
    TalonFXConfiguration,
)
from phoenix6.controls import VoltageOut
from phoenix6.hardware import TalonFX
from phoenix6.signals import NeutralModeValue
from wpilib import SmartDashboard


class ExampleMotorSubsystem(commands2.Subsystem):
    """Starter subsystem driving a single Kraken X60 / TalonFX with simulation visualization.

    Note: Uses `phoenix6.hardware.TalonFX` directly for now. Once `FROGlib` is updated for
    Phoenix 6 26.x (`with_absolute_sensor_discontinuity_point`), mechanisms can migrate to
    `froglib.ctre.FROGTalonFX`.
    """

    def __init__(self) -> None:
        super().__init__()
        self.motor = TalonFX(constants.kExampleMotorCANID)

        config = TalonFXConfiguration()
        config.motor_output = MotorOutputConfigs().with_neutral_mode(
            NeutralModeValue.BRAKE
        )
        config.current_limits = (
            CurrentLimitsConfigs()
            .with_supply_current_limit(40.0)
            .with_supply_current_limit_enable(True)
        )
        config.feedback.sensor_to_mechanism_ratio = constants.kExampleMotorGearRatio
        self.motor.configurator.apply(config)

        self._voltage_request = VoltageOut(0.0)
        self._target_voltage = 0.0

        # Mechanism2d canvas so students can see the simulated motor spin in SimGUI / Glass
        self.mech = wpilib.Mechanism2d(2.0, 2.0)
        root = self.mech.getRoot("SpinnerRoot", 1.0, 1.0)
        self._arm = root.appendLigament(
            "SpinnerArm",
            0.75,
            0.0,
            6,
            wpilib.Color8Bit(wpilib.Color.kLimeGreen),
        )
        SmartDashboard.putData("ExampleMotor/Mechanism", self.mech)

    def set_voltage(self, volts: float) -> None:
        """Command the motor to a target output voltage."""
        self._target_voltage = float(volts)
        self.motor.set_control(self._voltage_request.with_output(self._target_voltage))

    def stop(self) -> None:
        """Stop the motor by commanding 0 V."""
        self.set_voltage(0.0)

    def get_target_voltage(self) -> float:
        """Return the last commanded target voltage."""
        return self._target_voltage

    def get_applied_voltage(self) -> float:
        """Return the motor controller's reported applied voltage."""
        return float(self.motor.get_motor_voltage().value)

    def get_velocity_rps(self) -> float:
        """Return mechanism velocity in rotations per second."""
        return float(self.motor.get_velocity().value)

    def get_position_rotations(self) -> float:
        """Return mechanism position in rotations."""
        return float(self.motor.get_position().value)

    def run_voltage_command(self, volts: float) -> commands2.Command:
        """Inline command factory that runs the motor at `volts` until interrupted/ended."""
        return self.startEnd(lambda: self.set_voltage(volts), self.stop)

    def periodic(self) -> None:
        """Update dashboard telemetry and Mechanism2d angle every robot loop."""
        angle_deg = (self.get_position_rotations() * 360.0) % 360.0
        self._arm.setAngle(angle_deg)

        SmartDashboard.putNumber("ExampleMotor/TargetVolts", self._target_voltage)
        SmartDashboard.putNumber(
            "ExampleMotor/AppliedVolts", self.get_applied_voltage()
        )
        SmartDashboard.putNumber("ExampleMotor/VelocityRPS", self.get_velocity_rps())
        SmartDashboard.putNumber(
            "ExampleMotor/PositionRot", self.get_position_rotations()
        )
        SmartDashboard.putBoolean(
            "ExampleMotor/Running", abs(self._target_voltage) > 0.01
        )
