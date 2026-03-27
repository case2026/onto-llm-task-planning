#!/usr/bin/env python
import os
import sys
import copy
import rospy
import moveit_commander
import moveit_msgs.msg
import subprocess
import json
import numpy as np
import math
import actionlib

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)


from six.moves import input
from std_msgs.msg import String
from control_msgs.msg import FollowJointTrajectoryAction, FollowJointTrajectoryGoal, FollowJointTrajectoryResult
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from franka_gripper.msg import MoveAction, MoveGoal, GraspAction, GraspGoal, GraspEpsilon
from actionlib import SimpleActionClient
from math import radians, pi, sin
from geometry_msgs.msg import PoseStamped,Pose
from tf.transformations import quaternion_from_euler, quaternion_multiply
from geometry_msgs.msg import WrenchStamped
from franka_msgs.msg import FrankaState
from controller_manager_msgs.srv import SwitchController, SwitchControllerRequest
from moveit_commander import RobotCommander



class Goal():
    def __init__(self, x, y, z, dx, dy, dz, dw):
        self.x = x
        self.y = y
        self.z = z
        self.dx = dx
        self.dy = dy
        self.dz = dz
        self.dw = dw

    def copy(self):
        return Goal(self.x, self.y, self.z, self.dx, self.dy, self.dz, self.dw)

class Plan():
    def __init__(self, plan_elements, move_group_obj):
        self.plan_elements = plan_elements
        PlanEl.move_group_obj = move_group_obj

    def remove(self, pose_name):
        self.plan_elements = [plan_el for plan_el in self.plan_elements if plan_el.pose_name != pose_name]

    def execute(self):
        for plan_el in self.plan_elements:
            plan_el.execute()

class PlanEl():
    def __init__(self, action, para):
        self.action = action
        self.para = para

    def execute(self):
        if self.action == "move_joint":
             self.move_group_obj.move_joint(self.para)
        if self.action == "move_cartesian":
             self.move_group_obj.move_cartesian(self.para)

        if self.action == "grasp_tool_cube":
             self.move_group_obj.grasp_tool_cube()
        if self.action == "grasp_with_tool_cube":
             self.move_group_obj.grasp_with_tool_cube()
        if self.action == "open_tool_cube":
            self.move_group_obj.open_tool_cube()
        if self.action == "grasp_without_tool_cube":
             self.move_group_obj.grasp_without_tool_cube()
        if self.action == "open_gripper":
             self.move_group_obj.open_gripper()

        if self.action == "insertion":
            # insertion1(1.2, 0.021), insertion3(1, 0.03)
            self.move_group_obj.insertion(self.para[0], self.para[1])

        if self.action == "screw":
            # insertion2(1, 0.0), 
            self.move_group_obj.screw(self.para[0], self.para[1], self.para[2])

        if self.action == "gear_engagement":
            # gear_engagement1 (1, 0.032)
            self.move_group_obj.insertion(self.para[0], self.para[1])
            self.move_group_obj.gear_engagement()




        
class Franka_control(object):

    def __init__(self):
        super(Franka_control, self).__init__()
        moveit_commander.roscpp_initialize(sys.argv)

        # Provides information such as the robot's kinematic model and the robot's current joint states
        robot = moveit_commander.RobotCommander()

        # This provides a remote interface for getting, setting, and updating the robot's internal understanding of the surrounding world:
        scene = moveit_commander.PlanningSceneInterface()

        # This object is an interface to a planning group (group of joints). This interface can be used to plan and execute motions:
        group_name = "panda_arm"
        move_group = moveit_commander.MoveGroupCommander(group_name)

        # Publisher used to display trajectories in Rviz:
        display_trajectory_publisher = rospy.Publisher("/move_group/display_planned_path", moveit_msgs.msg.DisplayTrajectory, queue_size=20)

        # Misc variables
        self.box_name = ""
        self.robot = robot
        self.scene = scene
        self.move_group = move_group
        self.display_trajectory_publisher = display_trajectory_publisher
        self.planning_frame = move_group.get_planning_frame()
        self.eef_link = move_group.get_end_effector_link()
        self.group_names = robot.get_group_names()
        self.n_executions = 0

        self.start_clients()
        
        # Insertion pre-pose
        self.insertion_pose_pre = Pose()

        rospy.Subscriber("/franka_state_controller/F_ext", WrenchStamped, self.force_callback, tcp_nodelay=True)
        rospy.Subscriber('/franka_state_controller/franka_states', FrankaState, self.state_callback, tcp_nodelay=True)
        self.pub = rospy.Publisher('/cartesian_impedance_example_controller/equilibrium_pose', PoseStamped, queue_size=10)
        
        # Read JSON database
        config_path = os.path.join(os.path.dirname(__file__), "panda_config.json")
        with open(config_path, "r") as f:
            config = json.load(f)
        self.home_joint_positions = config["home_joint_positions"]
        self.known_poses_or = {}
        for name, values in config["known_poses"].items():
            self.known_poses_or[name] = Goal(*values)

        # Read filter parameters
        filter_params = config.get("filter_params", {})
        self.alpha = filter_params.get("alpha", 0.05)
        self.force_z_filtered = 0.0
        self.force_x_filtered = 0.0
        self.force_y_filtered = 0.0
        self.force_x = 0.0
        self.force_y = 0.0
        self.force_z = 0.0

        # Read insertion parameters
        insertion_params = config.get("insertion_params", {})
        self.A_x = insertion_params.get("A_x", 0.02)
        self.A_y = insertion_params.get("A_y", 0.03)
        self.freq_x = insertion_params.get("freq_x", 0.8)
        self.freq_y = insertion_params.get("freq_y", 1.0)
        self.phase = insertion_params.get("phase", pi / 2.0)
        self.k_z = insertion_params.get("k_z", 0.0001)
        self.D_x = insertion_params.get("D_x", 0.1)
        self.D_y = insertion_params.get("D_y", 0.1)

        # Read gripper parameters
        gripper_params = config.get("gripper_params", {})
        self.grasp_width_without_gripper = gripper_params.get("GRASP_WIDTH_WITHOUT_GRIPPER", 0.024)
        self.grasp_width_gripper = gripper_params.get("GRASP_WIDTH_GRIPPER", 0.028)
        self.grasp_speed = gripper_params.get("GRASP_SPEED", 0.05)
        self.grasp_with_tool_cube_force = gripper_params.get("GRASP_WITH_TOOL_CUBE_FORCE", 60.0)
        self.grasp_object_force = gripper_params.get("GRASP_OBJECT_FORCE", 40.0)
        self.gripper_width_gripper = gripper_params.get("GRIPPER_WIDTH_GRIPPER", 0.08)
        self.gripper_speed = gripper_params.get("GRIPPER_SPEED", 0.05)
        self.grasp_tool_cube_width_gripper = gripper_params.get("GRASP_TOOL_CUBE_WIDTH_GRIPPER", 0.043)
        self.open_gripper_width_gripper = gripper_params.get("OPEN_GRIPPER_WIDTH_GRIPPER", 0.08)

        self.Fz_threshold = 1.0  # If needed, can also be configured in config

        self.known_poses = copy.deepcopy(self.known_poses_or)

    def plan_and_execute(self, plan_name="gear_assembling"):
        """
        Plan and execute the specified motion plan.
        """
        self.known_poses = copy.deepcopy(self.known_poses_or)
        self.add_top_poses()

        config_path = os.path.join(os.path.dirname(os.path.realpath(__file__)), "plan_config.json")

        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Plan config file not found: {config_path}")
            
        with open(config_path, "r") as f:
            plan_config = json.load(f)

        plan_raw = plan_config.get(plan_name, [])
        plan_list = []
        for item in plan_raw:
            if len(item) == 2:
                plan_list.append(PlanEl(item[0], item[1]))
            else:
                rospy.logerr("Invalid plan element format in config: %s. Each element should be a list with 1 or 2 items." % str(item))
                break


            # if len(item) == 2:
            #     plan_list.append(PlanEl(item[0], item[1]))
            # elif len(item) == 1:
            #     plan_list.append(PlanEl(item[0]))

        plan = Plan(plan_list, self)
        plan.execute()
        self.n_executions += 1

    # ------ Helper functions for robot control and skills ------
    def start_clients(self):
        actions = {
            '/position_joint_trajectory_controller/follow_joint_trajectory': FollowJointTrajectoryAction,
            '/franka_gripper/grasp': GraspAction,
            '/franka_gripper/move': MoveAction
        }

        client_names = ["joint_trajectory", "grasp", "move_gripper"]
        self.clients = {}

        for i, action in enumerate(actions):
            action_client = SimpleActionClient(action, actions[action])
            rospy.loginfo("Waiting for '" + action + "' action to come up")
            action_client.wait_for_server()
            self.clients[client_names[i]] = action_client

    def state_callback(self, msg):
        """
        Callback function for the FrankaState topic. Updates the insertion pre-pose based on the current end-effector pose.
        :param msg: FrankaState message containing the current state of the robot, including the end-effector pose (O_T_EE).
        """
        self.insertion_pose_pre.position.x = msg.O_T_EE[12]
        self.insertion_pose_pre.position.y = msg.O_T_EE[13]
        self.insertion_pose_pre.position.z = msg.O_T_EE[14]
        self.insertion_pose_pre.orientation.x = msg.O_T_EE[0]
        self.insertion_pose_pre.orientation.y = msg.O_T_EE[1]
        self.insertion_pose_pre.orientation.z = msg.O_T_EE[2]
        self.insertion_pose_pre.orientation.w = msg.O_T_EE[3]

    def force_callback(self, msg):
        """
        Callback function for the force sensor topic. Applies a low-pass filter to the incoming force data to reduce noise.
        :param msg: WrenchStamped message containing the current force readings from the sensor.
        """
        self.force_get_z = msg.wrench.force.z
        self.force_get_x = msg.wrench.force.x
        self.force_get_y = msg.wrench.force.y
        self.force_z = self.alpha * self.force_get_z + (1 - self.alpha) * self.force_z
        self.force_x = self.alpha * self.force_get_x + (1 - self.alpha) * self.force_x
        self.force_y = self.alpha * self.force_get_y + (1 - self.alpha) * self.force_y

    def switch_controllers(self, start_controllers, stop_controllers, timeout=5.0):
        """
        Switch between ROS controllers by calling the controller_manager's switch_controller service.
        :param start_controllers: List of controller names to start
        :param stop_controllers: List of controller names to stop
        :param timeout: Timeout for the service call
        """
        rospy.wait_for_service('/controller_manager/switch_controller')
        try:
            switch_controller = rospy.ServiceProxy(
                '/controller_manager/switch_controller', SwitchController)
            req = SwitchControllerRequest()
            req.start_controllers = start_controllers
            req.stop_controllers = stop_controllers
            req.strictness = 1  # STRICT
            req.start_asap = True
            req.timeout = timeout
            resp = switch_controller(req)
            return resp.ok
        except rospy.ServiceException as e:
            rospy.logerr("Service call failed: %s" % e)
            return False

    def switch_to_impedance_control_mode(self):
        """
        Switch to impedance control mode.
        """
        success = self.switch_controllers(
            start_controllers=["cartesian_impedance_example_controller"],
            stop_controllers=["position_joint_trajectory_controller"])
        if not success:
            rospy.logerr("Failed to switch to impedance control!")
            return

    def switch_to_position_control_mode(self):
        """
        Switch to position control mode.
        """
        success = self.switch_controllers(
            start_controllers=["position_joint_trajectory_controller"],
            stop_controllers=["cartesian_impedance_example_controller"])
        if not success:
            rospy.logerr("Failed to switch to position joint trajectory control!")
            return

    def add_top_poses(self):
        """
        Add top poses for the robot's known poses.
        """
        for position in [
            "change_inward_gripper_position", 
            "pickup_position_shaft_large", "place_position_shaft_large",
            "pickup_position_shaft_small", "place_position_shaft_small",
            "pickup_position_screw", "place_position_screw",
            "pickup_position_gear_large", "place_position_gear_large",
            "place_position_gear_compound", 
            "pickup_position_gear_small", "place_position_gear_small",
        ]:
            self.known_poses[position + "_top"] = self.known_poses[position].copy()
            self.known_poses[position + "_top"].z += 0.12

        for position in ["pickup_position_gear_compound"]:
            self.known_poses[position + "_top"] = self.known_poses[position].copy()
            self.known_poses[position + "_top"].z += 0.18

        for position in ["change_clamp_gripper_position"]:
            self.known_poses[position + "_top"] = self.known_poses[position].copy()
            self.known_poses[position + "_top"].z += 0.18
    

    # ----- Utility functions -----
    def get_current_joint_positions(self):
        """
        Returns the current joint positions of the robot and logs them to the console.
        """
        current_joint_positions = self.move_group.get_current_joint_values()
        positions_str = ", ".join(["%.6f" % pos for pos in current_joint_positions])
        rospy.loginfo("Current joint positions: %s", positions_str)
        return current_joint_positions

    def get_current_end_effector_pose(self):
        """
        Get the current pose of the robot's end-effector and save it to a JSON file with a user-defined name.
        """
        current_pose = self.move_group.get_current_pose().pose
        key_name = input("Please enter the name for the current pose: ")
        pose_data = {
            key_name: {
                "Goal": (
                    current_pose.position.x,
                    current_pose.position.y,
                    current_pose.position.z,
                    current_pose.orientation.x,
                    current_pose.orientation.y,
                    current_pose.orientation.z,
                    current_pose.orientation.w
                )
            }
        }
        filename = 'Object_Pose.json'
        try:
            with open(filename, 'w') as json_file:
                json.dump(pose_data, json_file, indent=4)
            rospy.loginfo("Current Pose: (%.6f, %.6f, %.6f, %.6f, %.6f, %.6f, %.6f)" %
                        (current_pose.position.x, current_pose.position.y, current_pose.position.z,
                        current_pose.orientation.x, current_pose.orientation.y, current_pose.orientation.z,
                        current_pose.orientation.w))
            rospy.loginfo("Pose data saved to %s" % filename)
        except Exception as e:
            rospy.logerr("Failed to save pose data: %s" % str(e))
        return current_pose


    # ------ Basic motion functions -----
    def move_joint(self, pose_name):
        """
        Move the robot to a predefined joint position based on the specified pose name.
        :param pose_name: Name of the pose (string)
        """
        positions = self.home_joint_positions.get(str(pose_name))
        if positions is None:
            rospy.logerr("Unknown home pose: %s", pose_name)
            return
        self.move_group.set_joint_value_target(positions)
        self.move_group.go(wait=True)
        self.move_group.stop()

    def move_cartesian(self, pose_name):
        """
        Move the robot to a specified pose using Cartesian path planning.
        :param pose_name: Name of the target pose (string)
        """
        pose = self.known_poses[pose_name]
        wpose = self.move_group.get_current_pose().pose
        wpose.position.x, wpose.position.y, wpose.position.z = pose.x, pose.y, pose.z
        wpose.orientation.x, wpose.orientation.y, wpose.orientation.z, wpose.orientation.w = pose.dx, pose.dy, pose.dz, pose.dw

        (plan, _) = self.move_group.compute_cartesian_path([wpose], 0.01)
        goal = FollowJointTrajectoryGoal(trajectory=plan.joint_trajectory, goal_time_tolerance=rospy.Duration.from_sec(2))
        self.clients["joint_trajectory"].send_goal(goal)
        self.clients["joint_trajectory"].wait_for_result()
        result = self.clients["joint_trajectory"].get_result()

    def move_cartesian_relative(self, direction, length):
        """
        Move the robot end-effector along a specified direction (x, y, or z) by a given length.
        The function computes a new pose offset in the given direction and executes the Cartesian path.
        :param direction: Direction to move ('x', 'y', or 'z')
        :param length: Distance to move along the specified direction
        """
        wpose = self.move_group.get_current_pose().pose
        if direction == "x":
            wpose.position.x += length
        elif direction == "y":
            wpose.position.y += length
        elif direction == "z":
            wpose.position.z += length
        else:
            rospy.logerr("Wrong direction!")
        (plan, _) = self.move_group.compute_cartesian_path([wpose], 0.01)
        self.move_group.execute(plan, wait=True)

    def move_down(self, length):
        """
        Move the robot end-effector downwards along the z-axis by a specified length.
        This is a specialized version of move_cartesian_relative for the negative z direction.
        :param length: Distance to move down along the z-axis
        """
        self.move_group.set_max_velocity_scaling_factor(0.2)
        self.move_group.set_max_acceleration_scaling_factor(0.2)
        wpose = self.move_group.get_current_pose().pose
        wpose.position.z -= length
        (plan, _) = self.move_group.compute_cartesian_path([wpose], 0.01)
        self.move_group.execute(plan, wait=True)

    def move_top(self, height=0.12):
        """
        Move the robot to a safe pose at a specified height above the current position.
        :param height: Height to move up to (default is 0.12 meters)
        """
        self.move_cartesian_relative("z", height)

    # ------ Gripper control functions -----
    def move_gripper(self, width=None, speed=None, force=None):
        """
        Move the gripper to a specified width at a given speed and force.
        :param width: Target width to set the gripper
        :param speed: Speed at which to move the gripper 
        :param force: Force to apply when moving the gripper
        """
        goal = MoveGoal(width=width, speed=speed, force=force)
        self.clients["move_gripper"].send_goal(goal)
        self.clients["move_gripper"].wait_for_result()

    def grasp_without_tool_cube(self, width=None, speed=None, force=None):
        """
        Close the gripper to a specified width at a given speed and force, without using the gripper's fingers.
        This is used for grasping objects by pressing them against the environment rather than between the gripper fingers.
        :param width: Target width to close the gripper
        :param speed: Speed at which to close the gripper 
        :param force: Force to apply when closing the gripper
        """
        if width is None:
            width = self.grasp_width_without_gripper
        if speed is None:
            speed = self.grasp_speed
        if force is None:
            force = self.grasp_object_force
        epsilon = GraspEpsilon(inner=0.01, outer=0.01)
        goal = GraspGoal(width=width, epsilon=epsilon, speed=speed, force=force)
        self.clients["grasp"].send_goal(goal)
        self.clients["grasp"].wait_for_result()

    def open_gripper(self, width=None, speed=None):
        """
        Release the gripper to a specified width at a given speed.
        :param width: Target width to open the gripper
        :param speed: Speed at which to open the gripper 
        """
        if width is None:
            width = self.open_gripper_width_gripper
        if speed is None:
            speed = self.gripper_speed
        goal = MoveGoal(width=width, speed=speed)
        self.clients["move_gripper"].send_goal(goal)
        self.clients["move_gripper"].wait_for_result()
    

    def grasp_tool_cube(self, width=None, speed=None):
        """
        Change the gripper width to a specified value at a given speed. 
        This is used for adjusting the gripper width for different objects or tasks.
        :param width: Target width to set the gripper 
        :param speed: Speed at which to change the gripper width 
        """

        if width is None:
            width = self.grasp_tool_cube_width_gripper
        if speed is None:
            speed = self.grasp_speed
       
        epsilon = GraspEpsilon(inner=0.01, outer=0.01)
        goal = GraspGoal(width=width, epsilon=epsilon, speed=speed)
        self.clients["move_gripper"].send_goal(goal)
        self.clients["move_gripper"].wait_for_result()

    def grasp_with_tool_cube(self, width=None, speed=None, force=None):
        """
        Close the gripper to a specified width at a given speed and force.
        :param width: Target width to close the gripper
        :param speed: Speed at which to close the gripper 
        :param force: Force to apply when closing the gripper 
        """
        if width is None:
            width = self.grasp_width_gripper
        if speed is None:
            speed = self.grasp_speed
        if force is None:
            force = self.grasp_with_tool_cube_force

        epsilon = GraspEpsilon(inner=0.005, outer=0.005)
        goal = GraspGoal(width=width, epsilon=epsilon, speed=speed, force=force)
        self.clients["grasp"].send_goal(goal)
        self.clients["grasp"].wait_for_result()

    def open_tool_cube(self, width=None, speed=None):
        """
        Release the tool cube to a specified width at a given speed.
        :param width: Target width to release the tool cube
        :param speed: Speed at which to release the tool cube
        """

        if width is None:
            width = self.grasp_tool_cube_width_gripper
        if speed is None:
            speed = self.gripper_speed
        
        epsilon = GraspEpsilon(inner=0.01, outer=0.01)
        goal = GraspGoal(width=width, epsilon=epsilon, speed=speed)
        self.clients["move_gripper"].send_goal(goal)
        self.clients["move_gripper"].wait_for_result()

    # ------ Complex skill functions -----
    def insertion(self, amplitude_multi, depth):
        """
        Perform an insertion skill with sinusoidal motion in x/y and downward movement in z.
        Args:
            initial_pose: The starting pose for insertion.
            amplitude_multi: Amplitude multiplier for sinusoidal motion.
            depth: Depth to insert (not used directly here).
            A_x, A_y: Amplitudes for x and y sinusoidal motion.
            freq_x, freq_y: Frequencies for x and y sinusoidal motion.
            phase: Phase offset for x sinusoidal motion.
            force_x, force_y, force_z: Forces (not used directly here).
        """
        wpose = self.move_group.get_current_pose().pose
        initial_pose = copy.deepcopy(self.insertion_pose_pre)
        
        rospy.loginfo("Start Inserting!")

        success = self.switch_controllers(
            start_controllers=["cartesian_impedance_example_controller"],
            stop_controllers=["position_joint_trajectory_controller"])
        if not success:
            rospy.logerr("Failed to switch to impedance control!")
            return

        rate = rospy.Rate(10)
        t = 0.0

        current_pose = self.move_group.get_current_pose().pose
        target_z = wpose.position.z - 0.008  # Target z position for insertion

        # Move down along z with superimposed sinusoidal motion in x and y
        while (not rospy.is_shutdown()) and (current_pose.position.z > target_z):
            current_pose = self.move_group.get_current_pose().pose
            rospy.loginfo("Still need to go down along z: %s m", current_pose.position.z - target_z)

            msg = PoseStamped()
            msg.header.stamp = rospy.Time.now()
            msg.header.frame_id = "panda_link0"

            # Use Lissajous curve skill to generate x/y
            msg.pose.position.x = self.lissajous(initial_pose.position.x, amplitude_multi, self.A_x, self.freq_x, t, self.phase)
            msg.pose.position.y = self.lissajous(initial_pose.position.y, amplitude_multi, self.A_y, self.freq_y, t, 0)
            msg.pose.position.z = initial_pose.position.z - 0.01

            # Maintain initial orientation
            msg.pose.orientation.x = initial_pose.orientation.x
            msg.pose.orientation.y = initial_pose.orientation.y
            msg.pose.orientation.z = initial_pose.orientation.z
            msg.pose.orientation.w = initial_pose.orientation.w
            msg.pose.orientation = self.normalize_quaternion(msg.pose.orientation)

            self.pub.publish(msg)
            t += 1.0 / 10.0
            rate.sleep()

        success = self.switch_controllers(
            start_controllers=["position_joint_trajectory_controller"],
            stop_controllers=["cartesian_impedance_example_controller"])
        if not success:
            rospy.logerr("Failed to switch to position joint trajectory control!")
            return

        rospy.sleep(2)

        # Update pose to match final insertion position
        update_pose = self.move_group.get_current_pose().pose
        update_pose.position.x = wpose.position.x
        update_pose.position.y = wpose.position.y
        update_pose.position.z = current_pose.position.z
        update_pose.orientation.x = wpose.orientation.x
        update_pose.orientation.y = wpose.orientation.y
        update_pose.orientation.z = wpose.orientation.z
        update_pose.orientation.w = wpose.orientation.w

        (plan, _) = self.move_group.compute_cartesian_path([update_pose], 0.01)
        self.move_group.execute(plan, wait=True)

        self.move_down(depth)

    def normalize_quaternion(self, q):
        """
        Normalize a quaternion.
        :param q: Quaternion to normalize (geometry_msgs.msg.Quaternion)
        """
        norm = np.sqrt(q.x**2 + q.y**2 + q.z**2 + q.w**2)
        q.x /= norm
        q.y /= norm
        q.z /= norm
        q.w /= norm
        return q

    def lissajous(self, x0, amplitude_multi, A_x, freq_x, t, phase):
        """
        Calculate the x or y position based on a Lissajous curve for sinusoidal motion.
        :param x0: Initial position (x or y)
        :param amplitude_multi: Amplitude multiplier for the sinusoidal motion
        :param A_x: Amplitude of the sinusoidal motion in x direction
        :param freq_x: Frequency of the sinusoidal motion in x direction
        :param t: Time variable for the sinusoidal motion
        :param phase: Phase offset for the sinusoidal motion in x direction
        """
        return x0 + amplitude_multi * A_x * math.sin(2 * math.pi * freq_x * t + phase)


    def rotate_last_joint(self, angle, duration=5.0, acc=0.0):
        """
        Rotates the 7th joint of the robot arm by a specified angle.
        :param angle: The angle (in degrees) to rotate the 7th joint.
        :param duration: Duration (in seconds) for the rotation motion.
        :param acc: Acceleration for the 7th joint.
        """
        current_joint_positions = self.move_group.get_current_joint_values()
        goal = FollowJointTrajectoryGoal()
        goal.trajectory.joint_names = [
            'panda_joint1', 'panda_joint2', 'panda_joint3',
            'panda_joint4', 'panda_joint5', 'panda_joint6', 'panda_joint7'
        ]
        point = JointTrajectoryPoint()
        point.positions = current_joint_positions
        point.positions[6] += radians(angle)
        point.time_from_start = rospy.Duration(duration)
        point.accelerations = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, acc]
        point.velocities = [0.0] * 7
        goal.trajectory.points.append(point)
        goal.trajectory.header.stamp = rospy.Time.now() + rospy.Duration(1.0)
        self.clients["joint_trajectory"].send_goal(goal)
        self.clients["joint_trajectory"].wait_for_result()
        result = self.clients["joint_trajectory"].get_result()
        
        rospy.sleep(1.0)

    def rotate_last_joint_iterations(self, num_iterations=6):
        """
        Executes a screw-like operation by alternating gripper open/close and rotating the 7th joint.
        :param num_iterations: Number of times to repeat the screw operation (default is 6)
        """

        ''' Execute the place with rotation operation 6 times. '''
        for i in range(num_iterations): 
            self.open_tool_cube()
            self.rotate_last_joint(-90, duration=8.0)
            self.grasp_with_tool_cube()
            self.rotate_last_joint(90, duration=8.0)

    def screw(self, amplitude_multi, depth, num_iterations):
        """
        Executes a screw-like operation by alternating gripper open/close and rotating the 7th joint.
        :param num_iterations: Number of times to repeat the screw operation (default is 6)
        """
        self.insertion(amplitude_multi=amplitude_multi, depth=depth)
        self.rotate_last_joint_iterations(num_iterations=num_iterations)

    def gear_engagement(self):
        """ 
        Executes the gear engagement skill by moving down until a target force is reached, then performing a rotation. 
        """
        rospy.loginfo("Test engagement!")
        self.move_group.set_max_velocity_scaling_factor(0.3)
        self.move_group.set_max_acceleration_scaling_factor(0.05)
        current_cartesian_pose = self.move_group.get_current_pose().pose
        target_force = self.force_get_z + 0.03
        target_z = current_cartesian_pose.position.z - 0.007
        while(current_cartesian_pose.position.z > target_z):
            step = 0.0
            while(self.force_get_z < target_force):
                self.move_down(0.0005)
                step -= 0.0005
                if(step < -0.003):
                    return
            step -= 0.001
            self.move_down(step)
            self.rotate_last_joint(2.0, duration=3.0, acc=0.0)
            rospy.loginfo("External z force: %s", self.force_z)
            current_cartesian_pose = self.move_group.get_current_pose().pose


def main():
    try:
        interface = Franka_control()
        mode = rospy.get_param("~mode", "all")
        if mode in ["homing", "shaft_small", "screw", "shaft_large", "gear_small", "gear_compound", "gear_large", "gear_assembling"]:
            rospy.loginfo(f"Executing plan: {mode}")
            interface.plan_and_execute(plan_name=mode)
        elif mode == "getpose":
            rospy.loginfo("Reading current pose and gripper state...")
            interface.get_current_end_effector_pose()
        elif mode == "getjoint":
            rospy.loginfo("Reading current joint positions...")
            interface.get_current_joint_positions()
        elif mode == "move_up":
            interface.move_down(-0.05)
        elif mode == "init_pose":
            interface.move_joint("1")
        elif mode == "rotate_last_joint":
            interface.rotate_last_joint(90, duration=8.0)
        elif mode == "gear_engagement":
            interface.gear_engagement() 
        elif mode == "move_cartesian_relative":
            interface.move_cartesian_relative("z", 0.1)
        elif mode == "move_down":
            interface.move_down(0.1)
        elif mode == "move_top":
            interface.move_top(0.12)

        else:
            rospy.logwarn("Unknown mode specified, no action taken.")

    except rospy.ROSInterruptException:
        return
    except KeyboardInterrupt:
        return
    


if __name__ == "__main__":
    rospy.init_node("franka_controller", anonymous=True)
    main()
