import os
import sys
import json
import time
import glob
from typing import Dict, List, Any, Optional
from openai import OpenAI
from datetime import datetime
from google import genai

Prompt_PLC = """
You are an expert in PLC programming and industrial automation skill extraction. Analyze the following PLC XML code and extract skills from the PLC code.

PLC CODE TO ANALYZE:
{PLC_CODE}

EXTRACTION REQUIREMENTS:
1. For each skill, provide:
   - SkillName: The skill name with underscores, e.g., CE_Switch
   - restrictedBy_Capability: A brief description of what the skill does, it should be copied from the comments in the code.
   - hasSkillParameter: List of input variables/parameters. These parameters are typically defined in STRUCT interfaces or variable declarations., e.g., CGinterface.MODES
   - behaviorConformsTo: A list of state-machine states associated with the skill execution., e.g., INIT
2. Only extract TOP-LEVEL PLC skills.


OUTPUT FORMAT (JSON) with example:
{{
    "SkillList": [
        {{
            "SkillName": "CE_Switch",
            "restrictedBy_Capability": "Control_switch_positioning_and_initialization",
            "hasSkillParameter": ["CGinterface.MODES"],
            "behaviorConformsTo": [INIT]
        }},
        ...
    ]
}}
"""

Prompt_Robotics = """
You are an expert in robotics and skill extraction. Analyze the following Python code and extract skills from the methods.

PYTHONCODE TO ANALYZE:
{ROBOTICS_CODE}

EXTRACTION REQUIREMENTS:
1. For each skill, provide:
   - SkillName: The method name with underscores, it should be exactly the same as the function name in the code, e.g., "move_cartesian"
   - restrictedBy_Capability: A description of what the skill does. This should be copied from the comments in the code.
   - hasSkillParameter: List of input variables/parameters, excluding 'self'
   - consistsOf_AtomicSkill: if the skill is a compound skill, list the sub-skills it consists of
2. Only extract motion, grasp and complex skills, not helper function or utility functions.

OUTPUT FORMAT (JSON) with example:
{{
    "SkillList": [
        {{
            "SkillName": "move_cartesian",
            "restrictedBy_Capability": "Move the robot end-effector to a target position in Cartesian space",
            "hasSkillParameter": ["pose"],
            "consistsOf_AtomicSkill": []
        }},
        ...
    ]
}}
"""


class SkillExtractor:
    """Extract PLC/Robot skills from XML/Python files using LLM."""

    def __init__(self, model, log_file, input_file, output_file):
        """Initialize the skill extractor."""
        self.model = model
        self.input_file = input_file
        self.output_file = output_file
        self.tokens_total = 0

        # determine the skill type
        if input_file.endswith(".py"):
            self.skill_type = "robotics"
            self.prompt = Prompt_Robotics
        elif input_file.endswith(".xml"):
            self.skill_type = "plc"
            self.prompt = Prompt_PLC
        elif os.path.isdir(input_file):
            self.skill_type = "plc"
            self.prompt = Prompt_PLC
        else:
            raise ValueError(f"Invalid file type: {input_file}")


        # initialize the client
        if model == "gemini-3.1-flash-lite-preview" or model == "gemini-3.1-pro-preview":
            self.client = genai.Client(api_key="xxx")
        elif model == "gpt-5-nano" or model == "gpt-5.4":
            self.client = OpenAI(api_key="xxx")   
        else:
            raise ValueError(f"Invalid model: {model}")
        
        # log file setup
        file_name_without_extension = os.path.basename(self.input_file).split(".")[0]
        if log_file is None:
            self.log_file = f"skill_extraction_{self.model}_{file_name_without_extension}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:-3]}.log"
        else:
            self.log_file = log_file

    def _log(self, message: str):
        """Internal logger (file + console)."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
        log_entry = f"[{timestamp}] {message}"

        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(log_entry + "\n")

        print(log_entry)

    def load_file(self, file_path: str) -> str:
        """Read XML/Python file content."""
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()

        self._log(f"Successfully read file: {file_path}")
        return content
    
    def load_file_folder(self, file_folder: str) -> Dict[str, Any]:
        """Read all files in a folder and return a dictionary of file names and contents."""
        file_contents = {}
        for file in os.listdir(file_folder):
            if file.endswith(".py") or file.endswith(".xml"):
                file_contents[file] = self.load_file(os.path.join(file_folder, file))
        return file_contents


    def extract_skills_with_llm(self, input_path: str, file_extension: str) -> Dict[str, Any]:
        """Extract skills using LLM from a file or folder."""
        start_time = time.time()

        if os.path.isfile(input_path):
            file_content = self.load_file(input_path)
        elif os.path.isdir(input_path):
            file_contents = self.load_file_folder(input_path)
            file_content = "\n\n".join(
                [f"FILE: {name}\n{content}" for name, content in file_contents.items()]
            )
        else:
            raise ValueError(f"Input path does not exist: {input_path}")

        prompt = self.prompt.format(PLC_CODE=file_content, ROBOTICS_CODE=file_content)
        
        # Call LLM API
        api_start = time.time()

        if self.model == "gemini-3.1-flash-lite-preview" or self.model == "gemini-3.1-pro-preview":
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            if getattr(response, "usage_metadata", None) and getattr(response.usage_metadata, "total_token_count", None):
                self.tokens_total += response.usage_metadata.total_token_count
        elif self.model == "gpt-5-nano" or self.model == "gpt-5.4":
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert in robotics and skill extraction. Always respond with valid JSON."}, 
                    {"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            self.tokens_total += response.usage.total_tokens

        api_time = time.time() - api_start
        self._log(f"LLM API call completed in {api_time:.3f} seconds")
        self._log(f"Total tokens used: {self.tokens_total}")

        # save extracted skills to file
        if self.model == "gemini-3.1-flash-lite-preview" or self.model == "gemini-3.1-pro-preview":
            self.extracted_skills = response.text
        elif self.model == "gpt-5-nano" or self.model == "gpt-5.4":
            self.extracted_skills = response.choices[0].message.content

        # save to file
        file_name_without_extension = os.path.basename(self.input_file).split(".")[0]
        output_file_name = f"{self.skill_type}_skills_{self.model}_{file_name_without_extension}.json"
        if not os.path.exists(self.output_file):
            os.makedirs(self.output_file)
            with open(os.path.join(self.output_file, output_file_name), 'w', encoding='utf-8') as f:
                f.write(self.extracted_skills)
        else:
            with open(os.path.join(self.output_file, output_file_name), 'w', encoding='utf-8') as f:
                f.write(self.extracted_skills)
        self._log(f"Skills saved to: {self.output_file}")


if __name__ == "__main__":
    """Main function for skill extraction from Python and XML files."""
    
    model = "gpt-5.4"
    input_path = "SkillInput/PLCSkills"
    output_path = "SkillOutput/PLCSkills"
    extractor = SkillExtractor(model=model, log_file=None, input_file=input_path, output_file=output_path)
    file_extension = input_path.split(".")[-1]
    extractor.extract_skills_with_llm(input_path, file_extension)

