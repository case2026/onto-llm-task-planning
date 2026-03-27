import os
import sys
import json
import time
from typing import Dict, List, Any, Optional
from openai import OpenAI
from datetime import datetime
from google import genai
import re

SWRL_PROMPT = """You are an expert in OWL ontologies and SWRL (Semantic Web Rule Language) rule generation. Analyze the following ABox content and generate appropriate SWRL rules based on the requirements.

ABOX CONTENT TO ANALYZE:
```xml
{abox_content}
```

REQUIREMENT:
{requirement}

SWRL GENERATION REQUIREMENTS:
1. Analyze the ABox structure and identify relevant classes, properties, and individuals
2. Generate SWRL rules that fulfill the specified requirement
3. Use proper SWRL syntax with atoms, variables, and logical operators
4. Consider the ontology namespace and URIs when constructing rules
5. Ensure rules are logically consistent with the ABox content
6. Include appropriate variable bindings and property relationships
7. Generate multiple rules if the requirement involves complex logic

SWRL SYNTAX GUIDELINES:
- Use proper SWRL atom syntax: Class(?x), Property(?x, ?y), DifferentFrom(?x, ?y)
- Use commas to separate atoms in the antecedent (AND operation)
- Use variables starting with ? (e.g., ?x, ?y, ?product1, ?product2)
- Use proper namespace prefixes for classes and properties(e.g., CSS_Product
- CRITICAL: IEC61360_hasDataElement rather than CSS_hasDataElement)
- Follow the pattern: antecedent, antecedent -> consequent
- When writing the rule, do not include the swrlb: prefix. Instead, use the built-in functions directly (e.g., lessThanOrEqual, differentFrom).
- Literal strings should be enclosed in double quotes.
- Use add(?a, ?shaftD, 2) together with greaterThanOrEqual(?a, ?holeD) to express the diameter tolerance condition.
- Do not use the swrlb: prefix in the rule, also don't use the swrlb functions like add, subtract, multiply, divide, etc.
- For equality comparisons, use equal(?x, ?y); do not use stringEqual.
- Use differentFrom only between individuals or variables representing individuals. Use notEqual for datatype or string comparisons, such as notEqual(?cp, "place").

EXAMPLE OF THE EXACT FORMAT NEEDED (based on create_Rules.py):
rule_ur5e_contained_in_before_place_in = Imp()
rule_ur5e_contained_in_before_place_in.set_as_rule(
    "CSS_TechnicalProcess(?pA), CSS_TechnicalProcess(?pB), differentFrom(?pA, ?pB), "
    "CSS_hasInput(?pA, ?prodA), CSS_hasInput(?pB, ?prodB), sameAs(?prodA, ?prodB), "
    "CSS_hasProperty(?prodA, ?featA), CSS_hasProperty(?prodB, ?featB), CSS_matches(?featA, ?featB), "
    "IEC61360_hasDataElement(?featA, ?aDE), IEC61360_hasInstanceDescription(?aDE, ?aID), IEC61360_hasContactProcess(?aID, \"place\"), "
    "IEC61360_hasDataElement(?featB, ?bDE), IEC61360_hasInstanceDescription(?bDE, ?bID), IEC61360_hasContactProcess(?bID, \"push\") "
    "-> CSS_precedes(?pA, ?pB)"
)


OUTPUT FORMAT:
Generate rules in the EXACT format above that can be directly copied into create_Rules.py. Each rule should be formatted as:

rule_[descriptive_name] = Imp()
rule_[descriptive_name].set_as_rule(
    "[Complete SWRL rule string with proper line breaks and quotes]"
)

IMPORTANT FORMATTING REQUIREMENTS:
1. Use descriptive variable names like rule_[purpose]_[number]
2. Break long rule strings across multiple lines with proper indentation
3. Use double quotes for string literals within the rule
4. End each line with a comma except the last line before the arrow
5. Use proper line breaks and indentation for readability
6. Ensure the rule string is properly quoted and formatted for Python

Please analyze the ABox content and generate appropriate SWRL rules in the exact format shown above.
"""






SPARQL_PROMPT = """
You are an expert in OWL ontologies and SPARQL query generation. Analyze the following ABox content and generate appropriate SPARQL queries based on the requirements.

ABOX CONTENT TO ANALYZE:
```xml
{abox_content}
```

REQUIREMENT:
{requirement}

SPARQL GENERATION REQUIREMENTS:
1. Analyze the ABox structure and identify relevant classes, properties, and individuals
2. Generate SPARQL queries that fulfill the specified requirement
3. Use proper SPARQL syntax with SELECT, WHERE, and optional clauses
4. Consider the ontology namespace and URIs when constructing queries, Don't use PREFIX IEC61360: <http://example.org/SkillModelling#IEC61360_>, IEC61360 is not a namespace and don't use :, use _ instead.
5. Ensure queries are logically consistent with the ABox content
6. Include appropriate variable bindings and property relationships
7. Generate multiple queries if the requirement involves complex logic

SPARQL SYNTAX GUIDELINES:
- Use proper SPARQL syntax: CONSTRUCT, WHERE, OPTIONAL, FILTER, etc.
- Use variables starting with ? (e.g., ?x, ?y, ?product1, ?product2)
- Use proper RDF triple patterns: subject predicate object
- Use FILTER for conditions and comparisons
- Use OPTIONAL for optional matches
- Use UNION for alternative patterns
- Use proper namespace prefixes for classes and properties(e.g., CSS_Product, IEC61360_hasDataElement not CSS_hasDataElement)

EXAMPLES OF VALID SPARQL QUERIES:
Example :
```sparql
PREFIX :     <http://example.org/SkillModelling#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

CONSTRUCT {{
?proc a :CSS_TechnicalProcess ;
        :CSS_hasInput  ?prod ;
        :CSS_hasOutput ?prod ;
        rdfs:comment   ?label .
# optional convenience links
?prod :CSS_isInputFor  ?proc .
?prod :CSS_isOutputFor ?proc .
}}
WHERE {{
# Capability → gripper interface
?cap a :CSS_Capability ;
    :CSS_isSpecifiedBy ?gripIF .
?gripIF a :CSS_Property ;
        :IEC61360_hasDataElement ?gDE .
?gDE :IEC61360_hasInstanceDescription ?gID .
...
}}
```

OUTPUT FORMAT:
Please provide the SPARQL queries in the following format:

SPARQL Query 1:
[Complete SPARQL query with proper syntax]

SPARQL Query 2:
[Complete SPARQL query with proper syntax]

...

EXPLANATION:
[Brief explanation of what each query does and how it addresses the requirement]

Please analyze the ABox content and generate appropriate SPARQL queries for the given requirement.
"""


class RuleAndQueryGenerator:
    """Generate SWRL rules from ABox.owl and requirements using OpenAI API."""
    
    def __init__(self, model, output_file, log_file, generation_type, description):
        """Initialize the SWRL generator with OpenAI client."""
        self.model = model
        self.tokens_total = 0
        self.output_file = output_file

        # initialize the client
        if model == "gemini-3.1-flash-lite-preview" or model == "gemini-3.1-pro-preview":
            self.client = genai.Client(api_key="xxx")
        elif model == "gpt-5-nano" or model == "gpt-5.4":
            self.client = OpenAI(api_key="xxx")   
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

    def _generate_with_llm(self, abox_path: str, requirement: str, generation_type: str) -> Dict[str, Any]:
        """Generic method to generate SWRL rules or SPARQL queries using OpenAI API."""
        start_time = time.time()
        
        # Load ABox content
        abox_content = self.load_abox_content(abox_path)
        
        # Create appropriate prompt based on generation type
        if generation_type.lower() == "swrl":
            prompt = SWRL_PROMPT.format(abox_content=abox_content, requirement=requirement)
            system_message = "You are an expert in OWL ontologies and SWRL rule generation. Always provide syntactically correct SWRL rules."
            log_message = "Sending SWRL generation request to OpenAI..."
            success_message = "Successfully generated SWRL rules"
        elif generation_type.lower() == "sparql":
            prompt = SPARQL_PROMPT.format(abox_content=abox_content, requirement=requirement)
            system_message = "You are an expert in OWL ontologies and SPARQL query generation. Always provide syntactically correct SPARQL queries."
            log_message = "Sending SPARQL generation request to OpenAI..."
            success_message = "Successfully generated SPARQL queries"
        else:
            raise ValueError(f"Unsupported generation type: {generation_type}")
        
        self._log(log_message)
        
        # Call OpenAI API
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
                    {"role": "system", "content": system_message}, 
                    {"role": "user", "content": prompt}],
            )
            self.tokens_total += response.usage.total_tokens
        
        api_time = time.time() - api_start
        self._log(f"OpenAI API call completed in {api_time:.3f} seconds")
        self._log(f"Total tokens used: {self.tokens_total}")
        

        # save extracted skills to file
        if self.model == "gemini-3.1-flash-lite-preview" or self.model == "gemini-3.1-pro-preview":
            self.generation_result = response.text
        elif self.model == "gpt-5-nano" or self.model == "gpt-5.4":
            self.generation_result = response.choices[0].message.content
        
        # extract only the content inside ``` ```
        match = re.search(r"```(?:python)?\s*(.*?)```", self.generation_result, re.DOTALL)
        if match:
            self.generation_result = match.group(1)

        # save to file
        output_file_name = f"{self.generation_type}_{self.model}_{self.description}.txt"

        if not os.path.exists(self.output_file):
            os.makedirs(self.output_file)
            with open(os.path.join(self.output_file, output_file_name), 'w', encoding='utf-8') as f:
                f.write(self.generation_result)
        else:
            with open(os.path.join(self.output_file, output_file_name), 'w', encoding='utf-8') as f:
                f.write(self.generation_result)
        self._log(f"Generation result saved to: {output_file_name}")
        self._log(success_message)



if __name__ == "__main__":
    """Main function for rule and query generation."""
    
    
    # # Default paths - modify as needed
    abox_path = "../Ontology/ABox_Franka.owl"
    output_file = "Output/Rules"

    model = "gpt-5.4"
    # Franka shaft hole match
    output_file = "Output/Rules"
    log_file = None
    generation_type = "swrl"
    description = "1.Franka_shaft_hole_match"
    generator = RuleAndQueryGenerator(model=model, output_file=output_file, log_file=log_file, generation_type=generation_type, description=description)    
    generator._generate_with_llm(abox_path, requirement, generation_type)
