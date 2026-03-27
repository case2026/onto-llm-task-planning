#!/usr/bin/env python

import os
import sys
import json
import rospy
import moveit_commander
import numpy as np
import tf.transformations as tf_trans
import copy
from geometry_msgs.msg import Pose
from math import radians, pi, sin
from geometry_msgs.msg import WrenchStamped
import socket
import time 
from scipy.signal import butter, lfilter


from rtde_control import RTDEControlInterface
from rtde_receive import RTDEReceiveInterface


from ur_dashboard_msgs.srv import Load
from std_srvs.srv import Trigger
from ur_msgs.srv import SetSpeedSliderFraction
import subprocess

from pathlib import Path
base_dir = Path(__file__).resolve().parent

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
        print(self.action, self.para)
        if self.action == "homing":
            self.move_group_obj.homing()
        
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
            self.move_group_obj.switch_to_remote_control()
            rospy.sleep(2)
            self.move_group_obj.insertion(self.para[0])
            self.move_group_obj.switch_to_local_control()
            rospy.sleep(2)

        if self.action == "move_cartesian_relative":
            self.move_group_obj.move_cartesian_relative(self.para[0], self.para[1])
        if self.action == "press":
            self.move_group_obj.press(self.para[0], self.para[1])
            self.move_group_obj.move_cartesian_relative('z', 0.002)
        if self.action == "press_force":
            self.move_group_obj.press_force(self.para[0])
        if self.action == "push":
            self.move_group_obj.push(self.para[0], self.para[1], self.para[2])
            self.move_group_obj.move_cartesian_relative('z', -0.005)

        if self.action == "gear_engagement":
            # gear_engagement1 (1, 0.032)
            self.move_group_obj.insertion()
            self.move_group_obj.gear_engagement(force_threshold=0.8, move_step=0.0005, max_down=0.005, rotate_degree=2.5)
        




class UR5e_control:
    def __init__(self):
        super(UR5e_control, self).__init__()
        # Initialize MoveIt
        moveit_commander.roscpp_initialize(sys.argv)

        rospy.init_node("ur5e_controller", anonymous=True)

        self.robot = moveit_commander.RobotCommander()

        self.scene = moveit_commander.PlanningSceneInterface()
        
        # Initialize MoveGroup
        self.move_group = moveit_commander.MoveGroupCommander("manipulator")

        # Force threshold for insertion (Z-axis)
        self.Fz_threshold = 0.6

        # Compliance gain along Z during insertion
        self.k_z = 0.005

        # Damping parameters
        self.D_x = 0.1  # X-axis damping coefficient
        self.D_y = 0.1  # Y-axis damping coefficient
        
        # Pushing gain
        self.k = 0.02

        # Force sensor values
        self.force_x = 0.0
        self.force_y = 0.0
        self.force_z = 0.0
        rospy.Subscriber("/wrench", WrenchStamped, self.force_callback, tcp_nodelay=True)

        # Robotiq gripper TCP connection
        HOST = "172.16.15.9"  # Replace with UR robot IP
        PORT = 63352           # Robotiq TCP port
        self.robotiq = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        self.robotiq.connect((HOST,PORT))

        # Activate gripper (optional)
        # self.robotiq.sendall(b'SET ACT 1\n') 


        config_path = os.path.join(os.path.dirname(__file__), "ur5e_config.json")
        with open(config_path, "r") as f:
            config = json.load(f)
        self.known_poses_or = {}
        for name, values in config["known_poses"].items():
            self.known_poses_or[name] = Goal(*values)
        self.known_poses = copy.deepcopy(self.known_poses_or)

        self.n_executions = 0


    # ------ Helper functions for robot control and skills ------
    def force_callback(self, msg):
        """
        Callback to read force sensor values and set sign conventions.
        :param msg: WrenchStamped message containing force data
        """
        self.force_x = msg.wrench.force.x
        self.force_y = msg.wrench.force.y 
        self.force_z = -msg.wrench.force.z
        
    def plan_and_execute(self, plan_name="gear_assembling"):
        """
        Plan and execute a pick-and-place operation.
        :param plan_name: Name of the plan to execute, defined in plan_config.json
        """
        self.known_poses = copy.deepcopy(self.known_poses_or)
        self.add_top_poses()

        config_path = (base_dir / "plan_config.json").as_posix()
        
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
        # print("plan_list:", plan_list)
        plan = Plan(plan_list, self)
        plan.execute()
        self.n_executions += 1


    def add_top_pose(self, pose):
        """
        Move to a safe pose above the given pose (add +0.15m on Z).
        :param pose: The pose to move above. (tuple): (x, y, z, qx, qy, qz, qw)
        """
        safe_pose = (pose[0], pose[1], pose[2] + 0.15, pose[3], pose[4], pose[5], pose[6])
        self.move_cartesian(safe_pose)

    def add_top_poses(self):
        """
        Add top poses for the robot's known poses.
        """
        for position in [
            "inward_gripper_pose", "magnet_gripper_pose", "parallel_gripper_pose", "suction_gripper_pose", 
            "tape_pick_up_pose", "tape_place_in_base_pose", "tape_cover_pick_up_pose", "tape_cover_place_in_base_pose",
            "sticker_pick_up_pose", "sticker_place_in_container_pose", "tape_base_pick_up_pose", "tape_base_place_in_container_pose", 
            "clip_pick_up_pose", "clip_place_in_case_small_pose", "press_case_small_pose", 
            "case_small_pick_up_pose", "case_small_place_in_container_pose", "push_container_pose"
        ]:

            self.known_poses[position + "_top"] = self.known_poses[position].copy()
            self.known_poses[position + "_top"].z += 0.15
        for position in ["sticker_place_in_container_pose"]:
            self.known_poses[position] = self.known_poses[position].copy()
            self.known_poses[position].y += 0.01
            self.known_poses[position].x += -0.24
            self.known_poses[position].z += -0.13
            self.known_poses[position + "_top"] = self.known_poses[position].copy() 
            self.known_poses[position + "_top"].z += 0.18

        for position in ["clip_place_in_case_small_pose"]:
            self.known_poses[position] = self.known_poses[position].copy()
            self.known_poses[position].z += 0.035
            self.known_poses[position].y += -0.08
            self.known_poses[position + "_top"] = self.known_poses[position].copy()
            self.known_poses[position + "_top"].z += 0.15


        for position in ["press_case_small_pose"]:
            self.known_poses[position] = self.known_poses[position].copy()
            self.known_poses[position].z += 0.035
            self.known_poses[position].y += -0.08
            self.known_poses[position].z += 0.1
            self.known_poses[position].y += -0.08
            self.known_poses[position].z += -0.1
            self.known_poses[position + "_top"] = self.known_poses[position].copy()
            self.known_poses[position + "_top"].z += 0.15

        for position in ["shaft_large_pick_up_pose", "shaft_large_place_pose", 
                         "shaft_small_pick_up_pose", "shaft_small_place_pose", 
                         "gear_large_pick_up_pose", "gear_large_place_pose", 
                         "gear_small_pick_up_pose", "gear_small_place_pose",
                         "gear_compound_pick_up_pose", "gear_compound_place_pose",
                         "parallel_gripper1_pose", "clamp_gripper_pose"]:
            self.known_poses[position + "_top"] = self.known_poses[position].copy()
            self.known_poses[position + "_top"].z += 0.15

    def switch_to_local_control(self, doc='/programs/xinlong.urp', speed=0.5):
        """
        Switch UR5e to local control mode and load/play the specified URP program.
        :param doc: The path to the URP program file.
        :param speed: The speed to set for the UR5e.
        """
        
        rospy.wait_for_service('/ur_hardware_interface/dashboard/load_program')
        rospy.wait_for_service('/ur_hardware_interface/dashboard/play')
        rospy.wait_for_service('/ur_hardware_interface/set_speed_slider')
        
        try:
            # load URP program
            load = rospy.ServiceProxy('/ur_hardware_interface/dashboard/load_program', Load)
            resp1 = load(doc)  # replace with your actual URP path
            rospy.loginfo(f"Load response: {resp1.success}, {resp1.answer}")

            # play program (switch to Local Control)
            play = rospy.ServiceProxy('/ur_hardware_interface/dashboard/play', Trigger)
            resp2 = play()
            rospy.loginfo(f"Play response: {resp2.success}, {resp2.message}")

            # set speed
            set_speed = rospy.ServiceProxy('/ur_hardware_interface/set_speed_slider', SetSpeedSliderFraction)
            resp3 = set_speed(speed)
            rospy.loginfo(f"[Local] Set speed: {resp3.success}")

        except rospy.ServiceException as e:
            rospy.logerr(f"Service call failed: {e}")

    def switch_to_remote_control(self):
        """
        Switch UR5e to remote control mode.
        """
        rospy.wait_for_service('/ur_hardware_interface/dashboard/stop')
        try:
            stop = rospy.ServiceProxy('/ur_hardware_interface/dashboard/stop', Trigger)
            resp = stop()
            rospy.loginfo(f"Stop response: {resp.success}, {resp.message}")
        except rospy.ServiceException as e:
            rospy.logerr(f"Stop failed: {e}")


    def shutdown(self):
        """
        Shutdown MoveIt cleanly.
        """
        moveit_commander.roscpp_shutdown()
        rospy.loginfo("MoveIt shutdown complete")


    # ----- Utility functions -----
    def get_current_gripper_position(self):
        """
        Query current gripper position (raw).
        """
        self.robotiq.sendall(b'GET POS\n')
        self.data = self.robotiq.recv(2**10)
        print("Current gripper position (raw socket object):", self.robotiq)

    def get_current_end_effector_pose(self):
        """
        Print current end-effector pose.
        """
        wpose = self.move_group.get_current_pose().pose
        print(wpose)

    def check_grasp_success_by_position(self, target_position):
        """
        Heuristic grasp success check by reading gripper position.
        :param target_position: The commanded gripper position for grasping.
        """
        try:
            self.robotiq.sendall(b'GET POS\n')
            data = self.robotiq.recv(1024)
            # Expecting a response like: b'POS=xxx\n'
            pos_str = data.decode()
            pos_val = int(pos_str.split('=')[1])
            # If actual position deviates a lot from command, object might be in between
            if abs(pos_val - target_position) > 10:  # empirical threshold
                rospy.loginfo("Gripper grasp likely successful (by position).")
                return True
            else:
                rospy.logwarn("Gripper may not have grasped (by position).")
                return False
        except Exception as e:
            rospy.logwarn(f"Failed to read gripper position: {e}")
            return False
        
    # ------ Basic motion functions -----
    def move_ee_to_xyz(self, target_position):
        """
        Plan and execute a motion with MoveIt to a target position (keep default orientation).
        :param target_position: (tuple): (x, y, z) in base_link frame
        """
        target_pose = Pose()
        target_pose.position.x = target_position[0]
        target_pose.position.y = target_position[1]
        target_pose.position.z = target_position[2]
        target_pose.orientation.w = 1.0  # keep default orientation

        self.move_group.set_pose_target(target_pose)
        plan = self.move_group.plan()

        if plan[0]:
            self.move_group.execute(plan[1], wait=True)
            rospy.loginfo("Motion to target executed successfully")
        else:
            rospy.logwarn("Motion planning failed")

        self.move_group.stop()
        self.move_group.clear_pose_targets()

    def move_cartesian(self, pose_name):
        """
        Execute a Cartesian path to the target pose.
        :param pose (tuple): (x, y, z, qx, qy, qz, qw) in base_link frame
        """
        pose = self.known_poses[pose_name]
        self.move_group.set_max_velocity_scaling_factor(0.5)
        self.move_group.set_max_acceleration_scaling_factor(0.2)
        
        # Use current pose as a base and set target values
        wpose = self.move_group.get_current_pose().pose
        wpose.position.x, wpose.position.y, wpose.position.z = pose.x, pose.y, pose.z
        wpose.orientation.x, wpose.orientation.y, wpose.orientation.z, wpose.orientation.w = pose.dx, pose.dy, pose.dz, pose.dw

        (plan, fraction) = self.move_group.compute_cartesian_path([wpose], 0.01)

        if fraction > 0.1:
            self.move_group.execute(plan, wait=True)
            rospy.loginfo("Cartesian path executed successfully")
        else:
            rospy.logwarn("Cartesian path execution failed: only {:.2f}% completed".format(fraction * 100))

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

    def move_top(self):
        """
        Lift current end-effector pose by +0.1m on Z for safety.
        """
        wpose = self.move_group.get_current_pose().pose
        safe_pose = (wpose.position.x, wpose.position.y, wpose.position.z + 0.1,
                     wpose.orientation.x, wpose.orientation.y, wpose.orientation.z, wpose.orientation.w)
        self.move_cartesian(safe_pose)
    
    def move_down(self):
        """
        Lift current end-effector pose by -0.1m on Z for safety.
        """
        wpose = self.move_group.get_current_pose().pose
        safe_pose = (wpose.position.x, wpose.position.y, wpose.position.z - 0.1,
                     wpose.orientation.x, wpose.orientation.y, wpose.orientation.z, wpose.orientation.w)
        self.move_cartesian(safe_pose)

    def move_cartesian_safe(self, target_position):
        """
        Go via a safe pose, then to the target pose.
        :param target_position: (tuple): (x, y, z, qx, qy, qz, qw) in base_link frame
        """
        self.add_top_pose(target_position)
        self.move_cartesian(target_position)
        
    def move_joint(self, joint_angles):
        """
        Move to a specific joint configuration.
        :param joint_angles: list of 6 joint angles in radians
        """
        self.move_group.set_joint_value_target(joint_angles)
        plan = self.move_group.plan()

        if plan and plan[0]:
            self.move_group.execute(plan[1], wait=True)
            rospy.loginfo("Joint motion executed successfully")
        else:
            rospy.logwarn("Joint motion planning failed")

        self.move_group.stop()

    def homing(self):
        """
        Return UR5e to a predefined home joint configuration.
        """

        home_joint_values = [radians(90), radians(-90), radians(90), radians(-90), radians(-90), 0]
        self.move_joint(home_joint_values)

    # ------ Gripper control functions -----
    def move_gripper(self, position = 0, speed = 50, force = 50):
        """
        Activate and control the Robotiq gripper.
        :param position: Opening position [0-255], default 0
        :param speed: Speed [0-255], default 50
        :param force: Force [0-255], default 50
        """
        # self.robotiq.sendall(b'SET ACT 1\n')  # activation if needed
        self.robotiq.sendall(b'SET GTO 0\n')    # reset motion
        self.robotiq.sendall(b'SET MOD 1\n')    # set priority mode
        self.robotiq.sendall(f'SET POS {position}\n'.encode())  # set position
        self.robotiq.sendall(f'SET SPE {speed}\n'.encode())     # set speed
        self.robotiq.sendall(f'SET FOR {force}\n'.encode())     # set force
        self.robotiq.sendall(b'SET GTO 1\n')    # execute motion
        print(f"Pos={position}, Speed={speed}, Force={force}")

        time.sleep(2) 
    
    def open_gripper(self, position=0, speed=8, force=0):
        """
        Open the gripper fully.
        :param position: Opening position [0-255], default 0 (fully open)
        :param speed: Speed [0-255], default 8
        :param force: Force [0-255], default 0 (no force)
        """
        if position is None:
            position = 0
        if speed is None:
            speed = 8
        if force is None:
            force = 0
        self.move_gripper(position, speed, force)
    
    def grasp_with_tool_cube(self, position=240, speed=8, force=200):
        """
        Grasp with the tool cube.
        :param position: Gripper position for grasping, default 240
        :param speed: Speed for grasping, default 8
        :param force: Force for grasping, default 200
        """
        if position is None:
            position = 240
        if speed is None:
            speed = 8
        if force is None:
            force = 120
        self.move_gripper(position, speed, force)
    
    def grasp_without_tool_cube(self, position=250, speed=8, force=130):
        """
        Grasp without the tool cube.
        :param position: Gripper position for grasping, default 250
        :param speed: Speed for grasping, default 8
        :param force: Force for grasping, default 130
        """
        if position is None:
            position = 250
        if speed is None:
            speed = 8
        if force is None:
            force = 130
        self.move_gripper(position, speed, force)

    def grasp_tool_cube(self, position=110, speed=8, force=30):
        """
        Grasp the tool cube.
        :param position: Gripper position for grasping the tool cube, default 110
        :param speed: Speed for grasping, default 8
        :param force: Force for grasping, default 30
        """
        if position is None:
            position = 110
        if speed is None:
            speed = 8
        if force is None:
            force = 30
        self.move_gripper(position, speed, force)
    
    def open_tool_cube(self, position=100, speed=8, force=20):
        """
        Open the tool cube.
        :param position: Gripper position for opening the tool cube, default 100
        :param speed: Speed for opening, default 8
        :param force: Force for opening, default 20
        """
        if position is None:
            position = 100
        if speed is None:
            speed = 8
        if force is None:
            force = 20
        self.move_gripper(position, speed, force)

    # ------ Complex skill functions -----
    def rotate_joint(self, angle = 90, joint_index = 6):
        """
        Rotate a given joint by `angle` degrees (1-based index).
        :param angle: Rotation angle in degrees, default 90
        :param joint_index: Index of the joint to rotate (1-6), default
        """
        
        self.move_group.set_max_velocity_scaling_factor(0.5) 
        self.move_group.set_max_acceleration_scaling_factor(0.5) 

        print("Start rotating joint ", joint_index, " by ", angle, " degrees")
        current_joint_positions = self.move_group.get_current_joint_values()
        rotation_angle = radians(angle)
        current_joint_positions[joint_index - 1] += rotation_angle
        self.move_group.go(current_joint_positions)

    def rotate_joint_iterations(self, delta_degree, iterations=1):
        """
        Rotate joint-6 by a given degree amount.
        :param delta_degree: rotation angle in degrees
        :param iterations: number of iterations to apply the rotation
        """
        joint_positions = self.move_group.get_current_joint_values()
        for i in range(iterations):
            joint_positions[5] += radians(delta_degree)
            self.move_group.go(joint_positions, wait=True)
        self.move_group.stop()

    def press(self, force_threshold=5.0, press_distance=0.003):
        """
        Press down until reaching the given force threshold or distance.
        :param force_threshold: target force on Z [N]
        :param press_distance: max travel on Z [m]
        """
        self.move_group.set_max_velocity_scaling_factor(0.5)
        self.move_group.set_max_acceleration_scaling_factor(0.3)

        rospy.loginfo("Pressing down...")

        rate = rospy.Rate(100)
        total_distance = 0.0
        step = 0.0005  # step per iteration

        while not rospy.is_shutdown():
            base_pose = self.move_group.get_current_pose().pose
            if self.force_z < force_threshold and total_distance < press_distance:
                delta_z = min(self.k_z * (force_threshold - self.force_z), step, press_distance - total_distance)
                target_pose = copy.deepcopy(base_pose)
                target_pose.position.z = base_pose.position.z - delta_z
                total_distance += delta_z

                rospy.loginfo(f"Pressing... Force Z: {self.force_z:.2f} N, Distance: {total_distance:.4f} m")

                (plan, _) = self.move_group.compute_cartesian_path([target_pose], 0.01)
                self.move_group.execute(plan, wait=True)
            else:
                rospy.loginfo("Desired pressure or distance reached. Stopping.")
                break

            rate.sleep()
        rospy.sleep(2)

    def press_force(self, force_threshold=5.0):
        """
        Press along Z until the measured force exceeds the threshold.
        :param force_threshold: threshold [N]
        """
        init_force = self.force_z
        rospy.loginfo("Pressing down...")

        rate = rospy.Rate(100)
        while not rospy.is_shutdown():
            base_pose = self.move_group.get_current_pose().pose
            force = self.force_z

            if force < force_threshold:
                target_pose = copy.deepcopy(base_pose)
                delta_z = min(self.k_z * (force_threshold - force), 0.001)
                target_pose.position.z = base_pose.position.z - delta_z

                rospy.loginfo(f"Pressing... Force Z: {force:.2f} N")

                (plan, _) = self.move_group.compute_cartesian_path([target_pose], 0.01)
                self.move_group.execute(plan, wait=True)
            else:
                rospy.loginfo("Force threshold reached. Stop pressing.")
                break

            rate.sleep()
            
    def push(self, force_threshold=7.0, direction=None, push_distance=0.05):
        """
        Push along a given axis until force threshold or distance is reached.
        :param force_threshold: threshold [N]
        :param direction: axis direction, one-hot among [x,y,z]
        :param push_distance: max distance [m]
        """
        if direction is None:
            direction = [0, 1, 0]  # default Y-axis

        rospy.loginfo("Pushing...")

        self.move_group.set_max_velocity_scaling_factor(0.4)
        self.move_group.set_max_acceleration_scaling_factor(0.4)
        
        force = 0.0
        rate = rospy.Rate(100)
        total_distance = 0.0

        while not rospy.is_shutdown():
            base_pose = self.move_group.get_current_pose().pose

            if direction == [1, 0, 0]:
                force = self.force_x
                rospy.loginfo("Pushing in X-axis.")
            elif direction == [0, 1, 0]:
                force = self.force_y
                rospy.loginfo("Pushing in Y-axis.")
            elif direction == [0, 0, 1]:
                force = self.force_z
                rospy.loginfo("Pushing in Z-axis.")
            else:
                rospy.logwarn("Invalid direction.")

            if force < force_threshold and total_distance < push_distance:
                target_pose = copy.deepcopy(base_pose)
                delta_position = [min(self.k * (force_threshold - force) * d, 0.04, push_distance - total_distance if d != 0 else 0) for d in direction]
                target_pose.position.x += delta_position[0]
                target_pose.position.y += delta_position[1]
                target_pose.position.z += delta_position[2]
                total_distance += sum([abs(dp) for dp in delta_position])

                rospy.loginfo(f"Pushing... Force : {force:.2f} N. Distance: {total_distance:.4f} m.")

                (plan, _) = self.move_group.compute_cartesian_path([target_pose], 0.01)
                self.move_group.execute(plan, wait=True)
            else:
                rospy.loginfo("Desired pressure or distance reached. Stopping push.")
                break

            rate.sleep()

    def gear_engagement(self, force_threshold=5.0, move_step=0.0005, max_down=0.007, rotate_degree=0.005):
        """
        Attempt gear engagement: press down; if collision force exceeded, rotate joint-6 slightly and retry.
        :param force_threshold: Z-force delta threshold indicating contact
        :param move_step: downward step size [m]
        :param max_down: max downward travel [m]
        :param rotate_degree: rotation on joint-6 [deg] when contact detected
        """
        rospy.loginfo("Test engagement!")

        start_pose = self.move_group.get_current_pose().pose
        target_z = start_pose.position.z - max_down
        current_z = start_pose.position.z
        init_force_z = self.force_z
        print("Initial force_z:", init_force_z)
        step = 0.0
        while current_z > target_z and not rospy.is_shutdown():
            diff = self.force_z - init_force_z
            if diff < force_threshold:
                self.move_cartesian_relative('z', -move_step)
                rospy.sleep(0.05)
                current_z -= move_step
                step += move_step
                print(diff, "N")
            else:
                print(diff, "N")
                print("Reset")
                self.move_cartesian_relative('z', step)
                current_z += step
                self.rotate_joint_iterations(rotate_degree)
                step = 0.0
                rospy.sleep(0.5)

        rospy.loginfo("Gear engagement test completed")

    def insertion(self,deep=0.01):
        """
        Perform insertion by switching to remote control, executing the insertion URP program, and switching back.
        :param deep: insertion depth in meters
        """

        # Robot IP
        robot_ip = "172.16.15.9"  
        rtde_c = RTDEControlInterface(robot_ip)
        rtde_r = RTDEReceiveInterface(robot_ip)

        # Target pose [x, y, z, rx, ry, rz]
        # target_pose = [0.3, 0.0, 0.4, 0.0, 3.14, 0.0]

        # Get current pose as target
        target_pose = rtde_r.getActualTCPPose()

        # Related parameters: stiffness, damping and integral term arrays
        Kp_pos = np.array([200.0, 200.0, 28.0])
        Kd_pos = np.array([10.0, 10.0, 1.5])
        Ki_pos = np.array([30.0, 30.0, 10.0])

        Kp_ori = np.array([100.0, 100.0, 80.0])
        Kd_ori = np.array([10.0, 10.0, 8.0])
        Ki_ori = np.array([20.0, 20.0, 18.0])

        # Initialize integral term
        integral_error = np.zeros(3)  
        integral_error_ori = np.zeros(3) 

        # Lissajous trajectory parameters
        A_x = 0.003
        A_y = 0.003
        freq_x = 1.5
        freq_y = 1.0
        sphase = np.pi / 2.0

        # Test parameters
        # A_x = 0.1
        # A_y = 0.1
        # freq_x = 0.5
        # freq_y = 0.3
        # sphase = pi / 2.0

        # Initial values of target pose
        base_x = target_pose[0]
        base_y = target_pose[1]
        base_z = target_pose[2]

        # Control cycle
        dt = 0.002  # 500Hz

        # Force control parameters
        task_frame = [0, 0, 0, 0, 0, 0]         # Force control reference point, base frame
        selection_vector = [1, 1, 1, 0, 0, 0]   # Full 6-DOF impedance
        force_mode_type = 2                     # Fixed reference frame
        speed_limits = [1.0, 1.0, 1.0, 0.5, 0.5, 0.5]  # Max speed limits

        try:
            prev_pose = np.array(rtde_r.getActualTCPPose())
            current_pose = rtde_r.getActualTCPPose()
            time.sleep(dt)

            # Start force mode
            rtde_c.forceMode(task_frame, selection_vector, [0,0,0,0,0,0],
                            force_mode_type, speed_limits)
            
            t0 = time.time()

            while current_pose[2] > base_z - deep :

                current_pose = rtde_r.getActualTCPPose()

                # Assume z value remains unchanged, or adjust as needed
                x = base_x + A_x * sin(2 * pi * freq_x * (time.time() - t0) + sphase)
                y = base_y + A_y * sin(2 * pi * freq_y * (time.time() - t0))
                if time.time() - t0 > 10.0 and time.time() - t0 < 11.0: 
                    middle_pose = rtde_r.getActualTCPPose()
                    z = middle_pose[2] + 0.003  # Keep z value unchanged
                elif time.time() - t0 <= 10.0:
                    z = base_z - 0.01 - deep 
                else:
                    t0 = time.time()
                    z = base_z - 0.01 - deep 
                    
                # Generate target pose
                target_pose[0] = x
                target_pose[1] = y
                target_pose[2] = z

                # Current pose
                current_pose_matrix = np.array(current_pose)

                # Read TCP speed
                velocity = np.array(rtde_r.getActualTCPSpeed())

                # Position and orientation errors
                pos_error = target_pose[:3] - current_pose_matrix[:3]
                ori_error = target_pose[3:] - current_pose_matrix[3:]

                # Integral of errors
                integral_error += pos_error * dt
                integral_error_ori += ori_error * dt

                # Limit integral errors
                integral_error = np.clip(integral_error, -0.1, 0.1)
                integral_error_ori = np.clip(integral_error_ori, -0.1, 0.1)

                # Desired wrench = stiffness term + damping term + integral term
                force = Kp_pos * pos_error + Kd_pos * velocity[:3] + Ki_pos * integral_error
                torque = Kp_ori * ori_error + Kd_ori * velocity[3:] + Ki_ori * integral_error_ori

                wrench = np.concatenate((force, torque)).tolist()

                # Send forceMode command
                rtde_c.forceMode(task_frame, selection_vector, wrench,
                                force_mode_type, speed_limits)

                # Update previous pose
                prev_pose = current_pose_matrix.copy()

                time.sleep(0.002)  # Maintain 500Hz

        finally:
            # Always stop force mode at the end
            rtde_c.forceModeStop()
            rtde_c.stopScript()


if __name__ == "__main__":
    controller = UR5e_control()

    mode = rospy.get_param("~mode", "all")
    if mode in ["tape", "sticker", "clip", "tape_in_container", "case_in_container", "close_container", "desk_cleanup", 
                "shaft_large", "shaft_small", "gear_large", "gear_small", "gear_compound", "gear_assembly", "test"]:
        rospy.loginfo(f"Executing plan: {mode}")
        controller.plan_and_execute(plan_name=mode)
    elif mode == "homing":
        controller.homing()
    controller.shutdown() 


