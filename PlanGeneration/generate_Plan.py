import os
import sys
import json
import time
import base64
from typing import Dict, List, Any, Optional
from openai import OpenAI
from datetime import datetime
from google import genai
from google.genai import types
import re

Robotic_task_planning = """You are an expert in robotic task planning. Analyze the following ABox, skills and poses content and generate appropriate task planning plans based on the requirements.

ABOX CONTENT TO ANALYZE:
```xml
{abox_content}
```

```json
{poses}
```

REQUIREMENT:
{requirement}

GENERATION REQUIREMENTS:
For the gear assembly task:
1. Use franka robot to assemble the gear. 
2. Only use skills and poses defined in the ABox and poses content, and ensure skill names and pose names MUST exactly match those in the ABox. Don't use process name as the skill name. In the poses content, the pick-up position is where an object is grasped, and the place position is where it is placed.
3. For simple tasks: 
- determine which objects can be assembled together and whether a tool cube is required by checking CSS_Property in the ABox. 
- Identify the correct process from CSS_TechnicalProcess and use the corresponding skill (e.g., an “insert” process requires the insert skill). 
- If a process name does not directly match a skill name, refer to the comments in the ABox to find the correct corresponding skill (e.g., "gear_mesh" means gear_engagement). You MUST ensure that the skill name be exactly one of the CSS_Skill or TSP_Skill defined in the ABox. 
- For all the grasp actions using tool cube, just use the grasp_with_tool_cube. Don't use e.g., grasp_object_with_FrankaClampGripper 
- The skill paramters should be exactly the samee as the skill parameters defined in the ABox. The pose name is already provided in the poses content. For the rest skill parameters, you can use the default skill parameters or just leave it as "None".

4. For simple tasks, start at the initial position. If a tool cube is required, grasp it. 
Then pick up the object, execute the task using the appropriate skill, then place the tool cube back. Finally, return to the initial position, and open the gripper. 
When using a tool cube, always return to the initial position after grasping it and again before placing it back.
5. For safety, always move first to the top position of the object or tool (denoted by adding “_top” to the pose), then move to the target position, grasp or place the object, and return to the top position. 
6. For complex tasks, you also need to consider the process precedances. 
- Check the ABox's CSS_precedes to find the precedence relations between the processes.
- The least degree of contact should be at first done



For the desk cleaning task:
1. Use ur5e robot to clean the desk.
2. Only use skills and poses defined in the ABox and poses content, and ensure skill names and pose names MUST exactly match those in the ABox. Don't use process name as the skill name. In the poses content, the pick-up position is where an object is grasped, and the place position is where it is placed.
3. For simple tasks: 
- determine which objects can be assembled together and whether a tool cube is required by checking CSS_Property in the ABox. 
- Identify the correct process from CSS_TechnicalProcess and use the corresponding skill (e.g., an “insert” process requires the insert skill). 
- If a process name does not directly match a skill name, refer to the comments in the ABox to find the correct corresponding skill (e.g., "open_gripper" or "open_tool_cube" means place the object in the container). You MUST ensure that the skill name be exactly one of the CSS_Skill or TSP_Skill defined in the ABox. 
- For all the grasp actions using tool cube, just use the grasp_with_tool_cube. Don't use e.g., grasp_object_with_UR5eDefaultGripper 
- The skill paramters should be exactly the samee as the skill parameters defined in the ABox. The pose name is already provided in the poses content. For the rest skill parameters, you can use the default skill parameters or just leave it as "None".
4. For simple tasks, start at the initial position. If a tool cube is required, grasp it. 
Then pick up the object, execute the task using the appropriate skill, then place the tool cube back. Finally, return to the initial position, and open the gripper. 
When using a tool cube, always return to the initial position after grasping it and again before placing it back.
5. For safety, always move first to the top position of the object or tool (denoted by adding “_top” to the pose), then move to the target position, grasp or place the object, and return to the top position. 
6. For complex tasks, you also need to consider the process precedances. 
- Check the ABox's CSS_precedes to find the precedence relations between the processes.
- The least degree of contact should be at first done
OUTPUT FORMAT (JSON) with Franka robot for gear assembly task example:
{{
    "plan": {{
        "shaft_small": [
            ["move_cartesian", "init_pose"],
            ["open_gripper", "None"],
            ["move_cartesian", "pickup_position_shaft_small_top"],
            ["move_cartesian", "pickup_position_shaft_small"],
            ["grasp_without_tool_cube", "None"],
            ["move_cartesian", "pickup_position_shaft_small_top"],
            ["move_cartesian", "place_position_shaft_small_top"],
            ["move_cartesian", "place_position_shaft_small"],
            ["insertion", [1.2, 0.021]],
            ["open_gripper", "None"],
            ["move_cartesian", "place_position_shaft_small_top"],
            ["move_cartesian", "init_pose"],
            ["open_gripper", "None"]
        ]
    }}
}}

OUTPUT FORMAT (JSON) with UR5e robot for desk cleaning task example:
{{
    "plan": {{
        "tape": [
            ["homing", "None"],
            ["open_gripper", "None"],
            ["move_cartesian", "inward_gripper_pose_top"],
            ["move_cartesian", "inward_gripper_pose"],
            ["grasp_tool_cube", "None"],
            ["move_cartesian", "inward_gripper_pose_top"],
            ["move_cartesian", "tape_pick_up_pose_top"],
            ["move_cartesian", "tape_pick_up_pose"],
            ["grasp_with_tool_cube", "None"],
            ["move_cartesian", "tape_pick_up_pose_top"],
            ["move_cartesian", "tape_place_in_base_pose_top"],
            ["move_cartesian", "tape_place_in_base_pose"],
            ["insertion", "None"],
            ["open_tool_cube", "None"],
            ["move_cartesian", "tape_place_in_base_pose_top"],
            ["move_cartesian", "inward_gripper_pose_top"],
            ["move_cartesian", "inward_gripper_pose"],
            ["open_gripper", "None"],
            ["move_cartesian", "inward_gripper_pose_top"],
            ["homing", "None"],
            ["move_cartesian", "suction_gripper_pose_top"],
            ["move_cartesian", "suction_gripper_pose"],
            ["grasp_tool_cube", "None"],
            ["move_cartesian", "suction_gripper_pose_top"],
            ["homing", "None"],
            ["move_cartesian", "tape_cover_pick_up_pose_top"],
            ["move_cartesian", "tape_cover_pick_up_pose"],
            ["grasp_with_tool_cube", "None"],
            ["move_cartesian", "tape_cover_pick_up_pose_top"],
            ["move_cartesian", "tape_cover_place_in_base_pose_top"],
            ["move_cartesian", "tape_cover_place_in_base_pose"],
            ["insertion", "None"],
            ["press", [7.0, 0.007]],
            ["open_tool_cube", "None"],
            ["move_cartesian", "tape_cover_place_in_base_pose_top"],
            ["move_cartesian", "suction_gripper_pose_top"],
            ["move_cartesian", "suction_gripper_pose"],
            ["open_gripper", "None"],
            ["homing", "None"],
            ["open_gripper", "None"]
        ]
    }}
}}
"""










MyJoghurt_task_planning = """
You are an expert in logistics and task planning. 
Analyze the following ABox content and generate appropriate task planning rules based on the requirements.

ABOX CONTENT TO ANALYZE:
```xml
{abox_content}
```

A factory map image is attached with this request. Use it together with the ABox content.

REQUIREMENT:
{requirement}

GENERATION REQUIREMENTS:

1. Connectivity Analysis: Use the neighbourInterface relations in the ABox to determine how conveyors and switches are physically connected.
Only connections explicitly defined in the ABox are valid. Do not invent new connections.

2. Fixed Start and End: The transport always follows this structure: C3_2 → S3_1 → ... → S3_4 → C3_5
Where:
- C3_2 is the start conveyor
- S3_1 is the input switch
- S3_4 is the output switch
- C3_5 is the destination conveyor
The bottle always enters the system through S3_1 and exits through S3_4.

3. Switch Direction Encoding: Each switch has four possible output directions:
- The factory map is rotated.
- 1 = East = down on the map (rotate downward on the factory map)
- 2 = South = left on the map (rotate to the left on the factory map)
- 3 = West = up on the map (rotate upward on the factory map)
- 4 = North = right on the map (rotate to the right on the factory map)

4. PathList Definition: PathList represents the sequence of conveyors reached after each switch decision.
- It should only include the conveyors, not the switches.
- PathList must NOT include C3_2.
- The final element of PathList must be C3_5.

5. Conveyor Compression Rule: If several conveyors are connected directly without passing through a switch, they form a conveyor segment.
You must only record the FIRST conveyor of such a segment in PathList.
Example: If the real path is: C2_8 → C2_9 → C3_6 and these conveyors are directly connected without switches, record only the first conveyor of the segment:
PathList = [C2_8], Remove conveyors such as C2_9 or C3_6 as they are not the first conveyor of the segment.

6. DirList Definition: DirList records only the output direction chosen at each switch.
Each element corresponds to one switch decision. The order of DirList must match the order of PathList.

Example:
DirList  = [4, 3]
PathList = [C3_3, C2_5]

Meaning:
- S3_1 sends the bottle north (DIR 4) to conveyor C3_3
- S3_2 sends the bottle west (DIR 3) to conveyor C2_5

7. Length Constraint: The length of PathList must be equal to the length of DirList. Each conveyor entry corresponds to exactly one switch action.

9. End Condition: The plan must end with:
- DirList[-1] = 1
- PathList[-1] = C3_5
This is because switch S3_4 sends the bottle east (DIR 1) into conveyor C3_5.

10: All user-specified waypoints are mandatory.
If the requirement says the path must pass through a conveyor (for example C1_6), then that conveyor must appear in the route.
Any path that does not pass through all required waypoints is invalid, even if it is shorter.
Defective components must never be used.

11: Validation Rules:
- The path starts from C3_2 and ends at C3_5.
- Every required waypoint mentioned in the requirement appears in the route in the correct order.
- No defective switch or defective component is used.
- Every adjacent pair in PathList must be physically reachable through exactly one valid switch action defined by neighbourInterface.
- DirList must match the actual output direction of each switch using the factory map orientation.
- For every adjacent pair in PathList, verify that there exists exactly one valid switch action connecting them according to neighbourInterface.
- The path must not include defective components.
- The path must not contain loops.
- The path must not reverse direction.
- The path must be the shortest valid route.
- All steps must follow valid physical connections.


OUTPUT FORMAT (JSON) with example:
{{
    "DirList": [4, 4, ...],
    "PathList": [C3_3, C3_4, ...],
    
}}



"""


class PlanGenerator:
    """Generate task planning plans from ABox.owl and requirements using LLM."""
    

    
    def __init__(self, model, output_file, log_file, generation_type, description):
        """Initialize the task planning generator with LLM client."""
        self.model = model
        self.tokens_total = 0
        self.output_file = output_file

        # initialize the client
        if model == "gemini-3.1-flash-lite-preview" or model == "gemini-3.1-pro-preview":
            self.client = genai.Client(api_key="xxx")
        elif model == "gpt-5-nano" or model == "gpt-5.4":
            self.client = OpenAI(
                api_key="xxx",
                timeout=180.0,
                max_retries=2,
            )
        else:
            raise ValueError(f"Invalid model: {model}")

        self.generation_type = generation_type
        self.description = description
        self.generation_result = None

        # log file setup
        if log_file is None:
            self.log_file = f"{self.generation_type}_{self.model}_{self.description}.log"
        else:
            self.log_file = log_file

    def _log(self, message: str):
        """Log a message with timestamp to both file and console."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
        log_entry = f"[{timestamp}] {message}"

        # Log to file
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry + "\n")

        # Also print to console
        print(log_entry)

    def _read_image_bytes(self, image_path: str) -> bytes:
        with open(image_path, "rb") as f:
            return f.read()

    def _read_image_base64(self, image_path: str) -> str:
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    def load_abox_content(self, abox_path: str) -> str:
        """Read ABox.owl file content as text."""
        try:
            with open(abox_path, 'r', encoding='utf-8') as file:
                content = file.read()
            self._log(f"Successfully read ABox file: {abox_path}")
            return content
        except FileNotFoundError:
            self._log(f"Error: ABox file not found: {abox_path}")
            raise
        except Exception as e:
            self._log(f"Error reading ABox file: {str(e)}")
            raise

    # def load_skills_content(self, skills_path: str) -> str:
    #     """Read skills content as text."""
    #     try:
    #         with open(skills_path, 'r', encoding='utf-8') as file:
    #             content = file.read()
    #         self._log(f"Successfully read skills file: {skills_path}")
    #         return content
    #     except FileNotFoundError:
    #         self._log(f"Error: Skills file not found: {skills_path}")
    #         raise
    #     except Exception as e:
    #         self._log(f"Error reading skills file: {str(e)}")
    #         raise

    def load_poses_content(self, poses_path: str) -> str:
        """Read poses content as text."""
        try:
            with open(poses_path, 'r', encoding='utf-8') as file:
                content = file.read()
            self._log(f"Successfully read poses file: {poses_path}")
            return content
        except FileNotFoundError:
            self._log(f"Error: Poses file not found: {poses_path}")
            raise
        except Exception as e:
            self._log(f"Error reading poses file: {str(e)}")
            raise

    def _generate_with_llm(self, abox_path: str, requirement: str, generation_type: str, factory_map: Optional[str] = None, skills_path: Optional[str] = None, poses_path: Optional[str] = None) -> Dict[str, Any]:
        """Generic method to generate task planning plans using LLM."""
        start_time = time.time()

        # Load ABox content
        abox_content = self.load_abox_content(abox_path)
        # if skills_path is not None:
        #     skills_content = self.load_skills_content(skills_path)
        if poses_path is not None:
            poses_content = self.load_poses_content(poses_path)
        else:
            # skills_content = None
            poses_content = None

        # Create appropriate prompt based on generation type
        if generation_type.lower() == "robotic":
            prompt = Robotic_task_planning.format(
                abox_content=abox_content,
                requirement=requirement,
                # skills=skills_content,
                poses=poses_content
            )
            system_message = "You are an expert in robotic task planning. Always provide syntactically correct task planning plans."
            log_message = "Sending robotic task planning generation request to LLM..."
            success_message = "Successfully generated robotic task planning plans"
        elif generation_type.lower() == "logictics":
            prompt = MyJoghurt_task_planning.format(
                abox_content=abox_content,
                requirement=requirement,
                factory_map=factory_map
            )
            system_message = "You are an expert in logistics and task planning. Always provide syntactically correct task planning plans."
            log_message = "Sending logistics task planning generation request to LLM..."
            success_message = "Successfully generated logistics task planning plans"
        else:
            raise ValueError(f"Unsupported generation type: {generation_type}")

        self._log(log_message)

        # Call LLM API
        api_start = time.time()

        if self.model == "gemini-3.1-flash-lite-preview" or self.model == "gemini-3.1-pro-preview":
            contents = [prompt]

            if factory_map is not None:
                image_bytes = self._read_image_bytes(factory_map)
                contents.append(
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type="image/png",
                    )
                )

            response = self.client.models.generate_content(
                model=self.model,
                contents=contents,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                ),
            )

            if getattr(response, "usage_metadata", None) and getattr(response.usage_metadata, "total_token_count", None):
                self.tokens_total += response.usage_metadata.total_token_count

            self.generation_result = response.text

        elif self.model == "gpt-5-nano" or self.model == "gpt-5.4":
            user_content = [{"type": "input_text", "text": prompt}]

            if factory_map is not None:
                base64_image = self._read_image_base64(factory_map)
                user_content.append({"type": "input_image", "image_url": f"data:image/png;base64,{base64_image}"})

            response = self.client.responses.create(
                model=self.model,
                input=[{"role": "system", "content": [{"type": "input_text", "text": system_message}]},
                        {"role": "user", "content": user_content},],
                text={"format": {"type": "json_object"}},
                reasoning={"effort": "high"},)

            self.tokens_total += getattr(getattr(response, "usage", None), "total_tokens", 0)
            self.generation_result = response.output_text

        api_time = time.time() - api_start
        self._log(f"OpenAI API call completed in {api_time:.3f} seconds")
        self._log(f"Total tokens used: {self.tokens_total}")

        # extract JSON content
        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", self.generation_result, re.DOTALL)
        if match:
            content = match.group(1)
        else:
            content = self.generation_result.strip()

        # parse JSON safely
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError:
            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                try:
                    parsed = json.loads(json_match.group(0))
                except json.JSONDecodeError:
                    parsed = {"PathList": [], "DirList": []}
            else:
                parsed = {"PathList": [], "DirList": []}

        # keep only required fields
        if generation_type.lower() == "robotic":
            if isinstance(parsed, dict):
                cleaned_result = {"plan": parsed.get("plan", {})}
            elif isinstance(parsed, list):
                plan = {}
                for item in parsed:
                    if isinstance(item, dict) and "plan" in item:
                        plan = item["plan"]
                cleaned_result = {"plan": plan}
            else:
                cleaned_result = {"plan": {}}

        elif generation_type.lower() == "logictics":
            if isinstance(parsed, dict):
                cleaned_result = {"PathList": parsed.get("PathList", []), "DirList": parsed.get("DirList", [])}
            elif isinstance(parsed, list):
                path_list = []
                dir_list = []
                for item in parsed:
                    if isinstance(item, dict):
                        if "PathList" in item:
                            path_list = item["PathList"]
                        if "DirList" in item:
                            dir_list = item["DirList"]
                cleaned_result = {"PathList": path_list, "DirList": dir_list}
            else:
                cleaned_result = {"PathList": [],"DirList": []}



        self.generation_result = cleaned_result

        output_file_name = f"{self.generation_type}_{self.model}_{self.description}.json"
        if not os.path.exists(self.output_file):
            os.makedirs(self.output_file)
            with open(os.path.join(self.output_file, output_file_name), 'w', encoding='utf-8') as f:
                json.dump(self.generation_result, f, indent=4)
        else:
            with open(os.path.join(self.output_file, output_file_name), 'w', encoding='utf-8') as f:
                json.dump(self.generation_result, f, indent=4)
        self._log(f"Generation result saved to: {output_file_name}")
        self._log(success_message)
        
if __name__ == "__main__":
    """Main function for rule and query generation."""
   
    generation_type = "robotic"
    model = "gpt-5.4"
    abox_path = "ABox_Franka_reasoned.owl"
    output_file = "Output/Robotic"
    # skills_path = "global_knowledge_base.json"
    poses_path = "panda_config.json"

    description = f"1.Franka_Shaft_large {i}"
    generator = PlanGenerator(model=model, output_file=output_file, log_file=None, generation_type=generation_type, description=description)
    requirement = """
    Pick up the shaft large and place it into the hole of the base.
    """
    generator._generate_with_llm(abox_path, requirement, generation_type, poses_path=poses_path)

