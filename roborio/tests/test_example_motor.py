"""Tests for ExampleMotorSubsystem, Commands2 button bindings, and auto scheduling."""

import time

import constants
import pytest
from commands.run_example_motor import RunExampleMotorCommand
from wpilib.simulation import DriverStationSim, JoystickSim


def _step_with_sim(control, duration: float) -> None:
    """Advance simulation time in small increments so Phoenix 6 sim ticks cleanly."""
    steps = max(1, int(duration / 0.02))
    for _ in range(steps):
        control.step_timing(seconds=0.02, autonomous=False, enabled=True)
        time.sleep(0.005)


def test_teleop_button_bindings_and_motor_physics(control, robot) -> None:
    """Verify Xbox A/B bindings schedule commands, drive the motor, and stop on release."""
    joystick = JoystickSim(constants.kDriverControllerPort)

    with control.run_robot():
        control.step_timing(seconds=0.1, autonomous=False, enabled=False)
        DriverStationSim.setAutonomous(False)
        DriverStationSim.setEnabled(True)
        DriverStationSim.notifyNewData()

        motor_sub = robot.container.example_motor
        assert motor_sub.get_target_voltage() == pytest.approx(0.0)

        # Press button A (raw button 1) -> RunExampleMotorCommand forward
        joystick.setRawButton(1, True)
        DriverStationSim.notifyNewData()
        _step_with_sim(control, 0.5)

        assert motor_sub.get_target_voltage() == pytest.approx(
            constants.kExampleRunVoltage
        )
        assert motor_sub.get_velocity_rps() > 0.1
        assert motor_sub.get_position_rotations() > 0.05

        # Release button A -> motor stops
        joystick.setRawButton(1, False)
        DriverStationSim.notifyNewData()
        _step_with_sim(control, 0.2)
        assert motor_sub.get_target_voltage() == pytest.approx(0.0)

        # Press button B (raw button 2) -> inline run_voltage_command reverse
        joystick.setRawButton(2, True)
        DriverStationSim.notifyNewData()
        _step_with_sim(control, 0.3)
        assert motor_sub.get_target_voltage() == pytest.approx(
            constants.kExampleReverseVoltage
        )

        # Release button B -> motor stops
        joystick.setRawButton(2, False)
        DriverStationSim.notifyNewData()
        _step_with_sim(control, 0.2)
        assert motor_sub.get_target_voltage() == pytest.approx(0.0)


def test_autonomous_command_schedules_and_cancels_on_teleop(control, robot) -> None:
    """Verify autonomous command runs when selected and cancels upon entering teleop."""
    with control.run_robot():
        motor_sub = robot.container.example_motor
        auto_cmd = RunExampleMotorCommand(
            motor_sub, constants.kExampleRunVoltage
        ).withTimeout(2.0)
        robot.container.auto_chooser.setDefaultOption("Test Auto", auto_cmd)

        # Enter autonomous
        control.step_timing(seconds=0.5, autonomous=True, enabled=True)
        assert auto_cmd.isScheduled()
        assert motor_sub.get_target_voltage() == pytest.approx(
            constants.kExampleRunVoltage
        )

        # Transition to teleop -> autonomousInit cancels autonomous command
        control.step_timing(seconds=0.2, autonomous=False, enabled=True)
        assert not auto_cmd.isScheduled()
        assert motor_sub.get_target_voltage() == pytest.approx(0.0)
