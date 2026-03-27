# CASE2026 — Ontology-guided LLM Task Planning

This repository implements an **ontology-driven framework for skill-based task planning using LLMs**, targeting:
- **Ontology development** for cross-domain skill modeling
- **Skill extraction** (from PLC XML or robot Python code into JSON skill descriptions)
- **Ontology rule/query generation** (SWRL + SPARQL)
- **Task planning** (e.g., Franka gear assembly, UR5e desk cleaning, logistics routine plan)
Concept flow: **Code/JSON inputs -> ontology population (TBox/ABox) -> rule reasoning -> LLM planning output**.
<p><strong>Demo video:</strong></p>
<p>
  <a href="docs/Video.mp4">
    <img src="docs/Concept.jpg" alt="Watch the demo video" width="900">
  </a>
</p>
Watch the Video by clicking on the image. 

## Repository structure

- `Ontology/`
  - `ABoxInput/`: JSON inputs for products/resources/skills (e.g., `ABox_Skill_Franka.json`)
  - OWL Tbox and ABoxes generation scripts 
- `SkillCollection/`
  - `extract_Skill.py`: LLM-based extraction of skills from `SkillInput/`
  - `SkillInput/`: example robot code and PLC skill sources
  - `SkillOutput/`: generated skill JSON files (created by the script)
- `RulesGeneration/`
  - `generate_Rules.py`: LLM-based generation of SWRL rules or SPARQL queries (saved as `.txt`)
  - `Output/`: generated rule/query text files (created by the script)
- `PlanGeneration/`
  - `generate_Plan.py`: LLM-based task-plan generation (saved as `.json`)
  - `panda_config.json`, `ur5e_config.json`: pose dictionaries used by the planner
  - `global_knowledge_base.json`: example of shared knowledge base
- `RobotControl/`
  - ROS packages / scripts for Franka and UR5e control

## Setup

### Python environment

Conda (recommended):

```bash
conda create -n ontollm python=3.11
conda activate ontollm
pip install -r requirements.txt
```

Notes:

- **`requirements.txt` is the minimal set** used across the repo. Some scripts may also need additional packages (e.g. `google-genai`, `rdflib`, `ortools`) depending on which parts you run.
- If OWL reasoning fails in your environment, try older versions:

```bash
pip install "owlready2==0.48" "rdflib==7.1.4"
```

### Java (optional, for OWL reasoners)

Some OWL reasoning setups require Java (depends on how you run reasoning and which reasoner is used):

```bash
sudo apt update
sudo apt install default-jre
java -version
```

## API keys / model configuration (important)

This project can call **OpenAI** and/or **Google Gemini** models.

- **OpenAI**: set an environment variable:

```bash
export OPENAI_API_KEY="your_key"
```

- **Gemini**: set a key similarly (if you use Gemini via `google-genai`).

## Quickstart 

### 1) Ontology creation

This step creates the **TBox** (schema) and the **ABoxes** (scenario instances) from the JSON files in `Ontology/ABoxInput/`.

From the repo root, run:

```bash
python Ontology/create_TBox.py

# Create ABoxes from JSON inputs
python Ontology/create_ABox_Franka.py
python Ontology/create_ABox_UR5e.py
python Ontology/create_ABox_MyJoghurt.py
```

### 1) Extract skills (PLC XML folder or robot Python file)

Edit `SkillCollection/extract_Skill.py` (near the bottom) and set:

- `model` (e.g., `"gpt-5.4"` or `"gemini-3.1-pro-preview"`)
- `input_path` (a `.py`, a single `.xml`, or a directory of PLC XMLs)
- `output_path`

Then run:

```bash
python SkillCollection/extract_Skill.py
```

### 2) Generate rules / queries (SWRL or SPARQL)

Edit `RulesGeneration/generate_Rules.py` and set:

- `abox_path`: path to your input ABox OWL (e.g., `../Ontology/ABox_Franka.owl`)
- `output_file`: output directory (e.g., `Output/Rules` or `Output/SPARQL`)
- `generation_type`: `"swrl"` or `"sparql"`
- `requirement`: the natural-language requirement that the LLM should satisfy

Then run:

```bash
python RulesGeneration/generate_Rules.py
```

You can run the domain rule scripts to validate inferred process relations in the ontology and export reasoned ABoxes (for example: `python Ontology/create_Rules_Franka.py`, `python Ontology/create_Rules_UR5e.py`, or `python Ontology/create_Rules_MyJoghurt.py`).

### 3) Generate task plans (robotic or logistics)

Edit `PlanGeneration/generate_Plan.py` and set:

- `generation_type`:
  - `"robotic"` for Franka/UR5e style plans
  - `"logictics"` (typo in code) for factory/logistics paths
- `abox_path`: reasoned OWL ABox file path (e.g., `ABox_UR5e_reasoned.owl`)
- `poses_path`: e.g., `PlanGeneration/ur5e_config.json` or `PlanGeneration/panda_config.json`
- `output_file`: output directory (e.g., `Output/Robotic`)
- `requirement`: task requirement text

Then run:

```bash
python PlanGeneration/generate_Plan.py
```

### 4) Execute Plan
Please refer to the readme in the folder RobotControl


## Contact

Jingyun Zhao (jingyun.zhao@tum.de)

