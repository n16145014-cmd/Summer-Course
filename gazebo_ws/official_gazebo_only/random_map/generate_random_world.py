#!/usr/bin/env python3

import random
import math
from pathlib import Path

INPUT_FILE = Path("../tutorial_map/robot_Automation.sdf")
OUTPUT_FILE = Path("robot_Automation_random.sdf")

# 場地範圍，對應你的牆壁 x = ±10, y = ±7
X_MIN, X_MAX = -8.0, 8.0
Y_MIN, Y_MAX = -5.5, 5.5

# 機器人出生點附近不要放障礙物
ROBOT_SAFE_RADIUS = 2.5

# 障礙物數量
NUM_OBSTACLES = 8

# 障礙物彼此最小距離
MIN_OBSTACLE_DISTANCE = 2.0


def distance(p1, p2):
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def is_valid_position(x, y, existing_positions):
    # 避開機器人出生點，假設 robot 起點在 x=0, y=0
    if distance((x, y), (0.0, 0.0)) < ROBOT_SAFE_RADIUS:
        return False

    # 避免障礙物彼此太近
    for pos in existing_positions:
        if distance((x, y), pos) < MIN_OBSTACLE_DISTANCE:
            return False

    return True


def make_box_obstacle(index, x, y, yaw, sx, sy, sz, color):
    r, g, b = color

    return f"""
    <!-- Random obstacle {index}: box -->
    <link name='random_obstacle_{index:02d}_box'>
        <pose>{x:.2f} {y:.2f} {sz / 2:.2f} 0 0 {yaw:.2f}</pose>

        <visual name='visual'>
            <geometry>
                <box>
                    <size>{sx:.2f} {sy:.2f} {sz:.2f}</size>
                </box>
            </geometry>
            <material>
                <ambient>{r:.2f} {g:.2f} {b:.2f} 1</ambient>
                <diffuse>{r:.2f} {g:.2f} {b:.2f} 1</diffuse>
                <specular>0.2 0.2 0.2 1</specular>
            </material>
        </visual>

        <collision name='collision'>
            <geometry>
                <box>
                    <size>{sx:.2f} {sy:.2f} {sz:.2f}</size>
                </box>
            </geometry>
        </collision>

        <sensor name='random_obstacle_{index:02d}_contact' type='contact'>
            <always_on>1</always_on>
            <update_rate>30</update_rate>
            <contact>
                <collision>collision</collision>
            </contact>
        </sensor>
    </link>
"""


def make_cylinder_obstacle(index, x, y, radius, height, color):
    r, g, b = color

    return f"""
    <!-- Random obstacle {index}: cylinder -->
    <link name='random_obstacle_{index:02d}_cylinder'>
        <pose>{x:.2f} {y:.2f} {height / 2:.2f} 0 0 0</pose>

        <visual name='visual'>
            <geometry>
                <cylinder>
                    <radius>{radius:.2f}</radius>
                    <length>{height:.2f}</length>
                </cylinder>
            </geometry>
            <material>
                <ambient>{r:.2f} {g:.2f} {b:.2f} 1</ambient>
                <diffuse>{r:.2f} {g:.2f} {b:.2f} 1</diffuse>
                <specular>0.2 0.2 0.2 1</specular>
            </material>
        </visual>

        <collision name='collision'>
            <geometry>
                <cylinder>
                    <radius>{radius:.2f}</radius>
                    <length>{height:.2f}</length>
                </cylinder>
            </geometry>
        </collision>

        <sensor name='random_obstacle_{index:02d}_contact' type='contact'>
            <always_on>1</always_on>
            <update_rate>30</update_rate>
            <contact>
                <collision>collision</collision>
            </contact>
        </sensor>
    </link>
"""


def make_wall_model():
    obstacle_blocks = []
    positions = []

    for i in range(1, NUM_OBSTACLES + 1):
        # 嘗試多次，直到找到合理位置
        for _ in range(100):
            x = random.uniform(X_MIN, X_MAX)
            y = random.uniform(Y_MIN, Y_MAX)

            if is_valid_position(x, y, positions):
                positions.append((x, y))
                break
        else:
            print(f"Warning: Could not place obstacle {i}")
            continue

        color = (
            random.uniform(0.2, 1.0),
            random.uniform(0.2, 1.0),
            random.uniform(0.2, 1.0),
        )

        obstacle_type = random.choice(["box", "box", "cylinder"])

        if obstacle_type == "box":
            sx = random.uniform(0.7, 1.8)
            sy = random.uniform(0.5, 2.2)
            sz = 1.0
            yaw = random.uniform(-1.57, 1.57)
            obstacle_blocks.append(make_box_obstacle(i, x, y, yaw, sx, sy, sz, color))
        else:
            radius = random.uniform(0.35, 0.65)
            height = 1.0
            obstacle_blocks.append(make_cylinder_obstacle(i, x, y, radius, height, color))

    obstacles_xml = "\n".join(obstacle_blocks)

    wall_model = f"""
        <model name='wall'>
            <static>true</static>
            <pose>0 0 0 0 0 0</pose>

            <!-- East wall -->
            <link name='east_wall'>
                <pose>10 0 0.5 0 0 0</pose>
                <visual name='visual'>
                    <geometry>
                        <box>
                            <size>0.3 14.0 1.0</size>
                        </box>
                    </geometry>
                    <material>
                        <ambient>0.1 0.1 0.1 1</ambient>
                        <diffuse>0.1 0.1 0.1 1</diffuse>
                        <specular>0.2 0.2 0.2 1</specular>
                    </material>
                </visual>
                <collision name='collision'>
                    <geometry>
                        <box>
                            <size>0.3 14.0 1.0</size>
                        </box>
                    </geometry>
                </collision>
                <sensor name='east_contact' type='contact'>
                    <always_on>1</always_on>
                    <update_rate>30</update_rate>
                    <contact>
                        <collision>collision</collision>
                    </contact>
                </sensor>
            </link>

            <!-- West wall -->
            <link name='west_wall'>
                <pose>-10 0 0.5 0 0 0</pose>
                <visual name='visual'>
                    <geometry>
                        <box>
                            <size>0.3 14.0 1.0</size>
                        </box>
                    </geometry>
                    <material>
                        <ambient>0.1 0.1 0.1 1</ambient>
                        <diffuse>0.1 0.1 0.1 1</diffuse>
                        <specular>0.2 0.2 0.2 1</specular>
                    </material>
                </visual>
                <collision name='collision'>
                    <geometry>
                        <box>
                            <size>0.3 14.0 1.0</size>
                        </box>
                    </geometry>
                </collision>
                <sensor name='west_contact' type='contact'>
                    <always_on>1</always_on>
                    <update_rate>30</update_rate>
                    <contact>
                        <collision>collision</collision>
                    </contact>
                </sensor>
            </link>

            <!-- North wall -->
            <link name='north_wall'>
                <pose>0 7 0.5 0 0 0</pose>
                <visual name='visual'>
                    <geometry>
                        <box>
                            <size>20.0 0.3 1.0</size>
                        </box>
                    </geometry>
                    <material>
                        <ambient>0.1 0.1 0.1 1</ambient>
                        <diffuse>0.1 0.1 0.1 1</diffuse>
                        <specular>0.2 0.2 0.2 1</specular>
                    </material>
                </visual>
                <collision name='collision'>
                    <geometry>
                        <box>
                            <size>20.0 0.3 1.0</size>
                        </box>
                    </geometry>
                </collision>
                <sensor name='north_contact' type='contact'>
                    <always_on>1</always_on>
                    <update_rate>30</update_rate>
                    <contact>
                        <collision>collision</collision>
                    </contact>
                </sensor>
            </link>

            <!-- South wall -->
            <link name='south_wall'>
                <pose>0 -7 0.5 0 0 0</pose>
                <visual name='visual'>
                    <geometry>
                        <box>
                            <size>20.0 0.3 1.0</size>
                        </box>
                    </geometry>
                    <material>
                        <ambient>0.1 0.1 0.1 1</ambient>
                        <diffuse>0.1 0.1 0.1 1</diffuse>
                        <specular>0.2 0.2 0.2 1</specular>
                    </material>
                </visual>
                <collision name='collision'>
                    <geometry>
                        <box>
                            <size>20.0 0.3 1.0</size>
                        </box>
                    </geometry>
                </collision>
                <sensor name='south_contact' type='contact'>
                    <always_on>1</always_on>
                    <update_rate>30</update_rate>
                    <contact>
                        <collision>collision</collision>
                    </contact>
                </sensor>
            </link>

{obstacles_xml}

            <plugin filename="libignition-gazebo6-touchplugin-system.so"
                    name="ignition::gazebo::systems::TouchPlugin">
                <target>vehicle_blue</target>
                <namespace>wall</namespace>
                <time>0.001</time>
                <enabled>true</enabled>
            </plugin>
        </model>
"""

    return wall_model


def replace_wall_model(original_text, new_wall_model):
    start_tag = "<model name='wall'>"
    start_index = original_text.find(start_tag)

    if start_index == -1:
        raise RuntimeError("Cannot find <model name='wall'> in input SDF.")

    # 從 wall model 開始，尋找對應的 </model>
    depth = 0
    i = start_index

    while i < len(original_text):
        next_open = original_text.find("<model", i)
        next_close = original_text.find("</model>", i)

        if next_close == -1:
            raise RuntimeError("Cannot find closing </model> for wall model.")

        if next_open != -1 and next_open < next_close:
            depth += 1
            i = next_open + len("<model")
        else:
            depth -= 1
            i = next_close + len("</model>")

            if depth == 0:
                end_index = i
                break
    else:
        raise RuntimeError("Failed to parse wall model.")

    return original_text[:start_index] + new_wall_model + original_text[end_index:]


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Cannot find {INPUT_FILE}")

    original_text = INPUT_FILE.read_text()
    new_wall_model = make_wall_model()
    new_text = replace_wall_model(original_text, new_wall_model)

    OUTPUT_FILE.write_text(new_text)

    print(f"Generated random world: {OUTPUT_FILE}")
    print(f"Number of obstacles: {NUM_OBSTACLES}")


if __name__ == "__main__":
    main()
