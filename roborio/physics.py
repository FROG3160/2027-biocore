#
# See the notes for the physics support in the robotpy-wpilib package
#

from typing import TYPE_CHECKING

import constants
import wpilib
import wpilib.simulation
from pyfrc.physics.core import PhysicsInterface
from wpimath.system.plant import DCMotor, LinearSystemId

if TYPE_CHECKING:
    from robot import FROGBot


class PhysicsEngine:
    """
    Simulation physics engine for 2027 BioCore robot.
    """

    def __init__(self, physics_controller: PhysicsInterface, robot: "FROGBot") -> None:
        self.physics_controller = physics_controller
        self.robot = robot

        gearbox = DCMotor.krakenX60(1)
        plant = LinearSystemId.DCMotorSystem(
            gearbox,
            constants.kExampleMotorMomentOfInertia,
            constants.kExampleMotorGearRatio,
        )
        self.motor_sim = wpilib.simulation.DCMotorSim(plant, gearbox)

    def update_sim(self, now: float, tm_diff: float) -> None:
        """
        Called when the simulation parameters for the program need to be updated.

        :param now: The current time as a float
        :param tm_diff: The amount of time that has passed since the last
                        time that this function was called
        """
        if tm_diff <= 0 or not hasattr(self.robot, "container"):
            return

        talon_sim = self.robot.container.example_motor.motor.sim_state
        talon_sim.set_supply_voltage(wpilib.RobotController.getBatteryVoltage())

        motor_voltage = talon_sim.motor_voltage
        self.motor_sim.setInputVoltage(motor_voltage)
        self.motor_sim.update(tm_diff)

        # TalonFXSimState expects raw rotor position (rotations) and velocity (RPS)
        rotor_rotations = (
            self.motor_sim.getAngularPositionRotations()
            * constants.kExampleMotorGearRatio
        )
        rotor_rps = (
            self.motor_sim.getAngularVelocityRPM() / 60.0
        ) * constants.kExampleMotorGearRatio

        talon_sim.set_raw_rotor_position(rotor_rotations)
        talon_sim.set_rotor_velocity(rotor_rps)

        wpilib.simulation.RoboRioSim.setVInVoltage(
            wpilib.simulation.BatterySim.calculate([self.motor_sim.getCurrentDraw()])
        )
