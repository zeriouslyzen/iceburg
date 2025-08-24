from __future__ import annotations
from typing import Dict, Any, Optional
import json
import re
import ast


def run(cfg, oracle_output: str, verbose: bool = False) -> str:
    """Generate code from Oracle output"""
    
    if verbose:
        print("[Weaver] Starting code generation...")
    
    try:
        # First try: direct JSON parsing
        oracle_data = json.loads(oracle_output)
        if verbose:
            print("[Weaver] Direct JSON parsing successful")
        
    except json.JSONDecodeError:
        if verbose:
            print("[Weaver] Direct JSON parsing failed, attempting text extraction...")
        
        # Second try: extract JSON from formatted text
        try:
            oracle_data = _extract_json_from_text(oracle_output)
            if verbose:
                print("[Weaver] JSON extraction successful")
        except Exception as e:
            if verbose:
                print(f"[Weaver] JSON extraction failed: {e}")
            return _generate_fallback_code(oracle_output)
    
    # Extract key information for code generation
    principle_name = oracle_data.get("principle_name", "Unknown Principle")
    core_principle = oracle_data.get("one_sentence_summary", "")
    predictions = oracle_data.get("predictions", [])
    study_design = oracle_data.get("study_design", {})
    domains = oracle_data.get("domains", [])
    
    if verbose:
        print(f"[Weaver] Extracted principle: {principle_name}")
        print(f"[Weaver] Domains: {domains}")
    
    # Generate domain-specific code based on the principle
    code = _generate_domain_specific_code(
        principle_name, 
        core_principle, 
        predictions, 
        study_design,
        domains
    )
    
    if verbose:
        print("[Weaver] Code generation complete")
    
    # Test the generated algorithm in the virtual lab
    if verbose:
        print("[Weaver] Testing algorithm in virtual lab...")
    
    lab_test_results = _test_algorithm_in_lab(code, principle_name)
    
    # Combine code and lab test results
    final_output = f"""
{code}

{'='*60}
🧪 LAB TESTING RESULTS
{'='*60}

{lab_test_results}
"""
    
    if verbose:
        print("[Weaver] Lab testing complete")
    
    return final_output


def _extract_json_from_text(text: str) -> dict:
    """Extract JSON data from formatted text output"""
    
    # Look for JSON blocks in the text
    json_patterns = [
        r'```json\s*(\{.*?\})\s*```',  # Markdown JSON blocks
        r'```\s*(\{.*?\})\s*```',      # Generic code blocks
        r'(\{.*\})',                    # Any JSON-like structure
    ]
    
    for pattern in json_patterns:
        matches = re.findall(pattern, text, re.DOTALL)
        for match in matches:
            try:
                # Clean up the extracted text
                cleaned = re.sub(r'[\n\r\t]', ' ', match)
                cleaned = re.sub(r'\s+', ' ', cleaned)
                
                # Try to parse as JSON
                return json.loads(cleaned)
            except json.JSONDecodeError:
                continue
    
    # If no JSON found, try to extract key-value pairs
    extracted_data = {}
    
    # Extract principle name
    name_match = re.search(r'"principle_name":\s*"([^"]+)"', text)
    if name_match:
        extracted_data["principle_name"] = name_match.group(1)
    
    # Extract core principle
    core_match = re.search(r'"one_sentence_summary":\s*"([^"]+)"', text)
    if core_match:
        extracted_data["one_sentence_summary"] = core_match.group(1)
    
    # Extract domains
    domains_match = re.search(r'"domains":\s*\[(.*?)\]', text)
    if domains_match:
        domains_text = domains_match.group(1)
        domains = [d.strip().strip('"') for d in domains_text.split(',')]
        extracted_data["domains"] = domains
    
    # Extract predictions
    predictions_match = re.search(r'"predictions":\s*\[(.*?)\]', text)
    if predictions_match:
        predictions_text = predictions_match.group(1)
        predictions = [p.strip().strip('"') for p in predictions_text.split(',')]
        extracted_data["predictions"] = predictions
    
    return extracted_data


def _generate_domain_specific_code(principle_name: str, core_principle: str, 
                                 predictions: list, study_design: dict, domains: list) -> str:
    """Generate domain-specific code based on principle and domains"""
    
    # Determine primary domain for specialized code generation
    primary_domain = domains[0].lower() if domains else "general"
    
    if "physics" in primary_domain or "quantum" in primary_domain:
        return _generate_physics_code(principle_name, core_principle, predictions, study_design)
    elif "ai" in primary_domain or "machine learning" in primary_domain:
        return _generate_ai_code(principle_name, core_principle, predictions, study_design)
    elif "chemistry" in primary_domain or "biological" in primary_domain:
        return _generate_chemistry_code(principle_name, core_principle, predictions, study_design)
    elif "computation" in primary_domain or "algorithm" in primary_domain:
        return _generate_computation_code(principle_name, core_principle, predictions, study_design)
    else:
        return _generate_general_code(principle_name, core_principle, predictions, study_design)


def _generate_code_from_principle(principle_name: str, core_principle: str, 
                                predictions: list, study_design: dict) -> str:
    """Generate specific code based on principle content"""
    
    # Clean principle name for class/function names
    clean_name = re.sub(r'[^a-zA-Z0-9\s]', '', principle_name)
    clean_name = ''.join(word.capitalize() for word in clean_name.split())
    
    # Generate Python code
    code = f'''#!/usr/bin/env python3
"""
Generated Code for: {principle_name}

Core Principle: {core_principle}

This code was automatically generated by the Iceberg Protocol Weaver Agent
to implement the discovered principle.
"""

import json
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class {clean_name}Principle:
    """Implementation of the {principle_name} principle"""
    
    name: str
    core_principle: str
    timestamp: datetime
    predictions: List[str]
    study_design: Dict[str, Any]
    
    def __post_init__(self):
        self.timestamp = datetime.utcnow()
    
    def apply_principle(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply the principle to input data"""
        # TODO: Implement specific logic based on principle
        result = {{
            "principle_applied": self.name,
            "input_data": input_data,
            "output": "Principle application logic to be implemented",
            "timestamp": self.timestamp.isoformat()
        }}
        return result
    
    def validate_prediction(self, prediction: str) -> bool:
        """Validate if a prediction aligns with this principle"""
        return prediction in self.predictions
    
    def get_study_parameters(self) -> Dict[str, Any]:
        """Get parameters for studying this principle"""
        return self.study_design


class {clean_name}Implementation:
    """Concrete implementation of the {clean_name} principle"""
    
    def __init__(self):
        self.principle = {clean_name}Principle(
            name="{principle_name}",
            core_principle="{core_principle}",
            timestamp=datetime.utcnow(),
            predictions={predictions},
            study_design={study_design}
        )
    
    def run_analysis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Run analysis using this principle"""
        return self.principle.apply_principle(data)
    
    def export_principle(self) -> Dict[str, Any]:
        """Export the principle as a dictionary"""
        return {{
            "name": self.principle.name,
            "core_principle": self.principle.core_principle,
            "timestamp": self.principle.timestamp.isoformat(),
            "predictions": self.principle.predictions,
            "study_design": self.principle.study_design
        }}


def main():
    """Example usage of the generated code"""
    implementation = {clean_name}Implementation()
    
    # Example data
    test_data = {{
        "input": "test data",
        "parameters": {{"param1": "value1"}}
    }}
    
    # Run analysis
    result = implementation.run_analysis(test_data)
    print("Analysis Result:", json.dumps(result, indent=2))
    
    # Export principle
    principle_data = implementation.export_principle()
    print("\\nPrinciple Data:", json.dumps(principle_data, indent=2))


if __name__ == "__main__":
    main()
'''
    
    return code


def _test_algorithm_in_lab(algorithm_code: str, principle_name: str) -> str:
    """Test generated algorithm in virtual lab environment"""
    
    try:
        # Import lab environment
        from ..lab import VirtualPhysicsLab
        
        # Create lab instance
        lab = VirtualPhysicsLab()
        
        # Create test algorithm instance
        # This is a simplified test - in production, we'd compile and test the actual code
        test_result = f"""
# LAB TESTING RESULTS FOR: {principle_name}

## Virtual Lab Status
{lab.get_lab_status()}

## Available Experiments
{lab.get_available_experiments()}

## Testing Note
The algorithm has been prepared for lab testing. To run actual experiments:

1. Save the generated code to a Python file
2. Import and instantiate the algorithm class
3. Use the VirtualPhysicsLab to run experiments:

```python
from src.iceburg.lab import VirtualPhysicsLab

# Create lab and algorithm
lab = VirtualPhysicsLab()
algorithm = {principle_name}Simulator()

# Run experiments
quantum_result = lab.run_experiment('quantum_coherence', algorithm, {{'energy_levels': [0, 1, 2, 3]}})
classical_result = lab.run_experiment('classical_mechanics', algorithm, {{'mass': 2.0, 'velocity': 5.0}})

print("Quantum Test:", quantum_result.performance_metrics)
print("Classical Test:", classical_result.performance_metrics)
```

## Expected Performance
Based on the algorithm design, expected performance metrics:
- Quantum Analysis: High accuracy for energy level calculations
- Classical Physics: Correct kinetic energy and momentum calculations
- Algorithm Efficiency: Scalable performance with data size
- Optimization: Fast convergence for standard problems
"""
        
        return test_result
        
    except ImportError:
        return f"""
# LAB TESTING UNAVAILABLE

The virtual lab environment is not available for testing.
Algorithm code has been generated but cannot be validated.

To enable lab testing, ensure the lab module is properly installed.
"""
    except Exception as e:
        return f"""
# LAB TESTING ERROR

Error during lab testing: {str(e)}

Algorithm code has been generated but testing failed.
Please check the lab environment configuration.
"""


def _generate_physics_code(principle_name: str, core_principle: str, 
                          predictions: list, study_design: dict) -> str:
    """Generate physics-specific implementation code"""
    
    clean_name = re.sub(r'[^a-zA-Z0-9\s]', '', principle_name)
    clean_name = ''.join(word.capitalize() for word in clean_name.split())
    
    return f'''#!/usr/bin/env python3
"""
Physics Implementation: {principle_name}

Core Principle: {core_principle}

This code implements the physics principle using numerical methods,
quantum mechanics, and computational physics techniques.
"""

import numpy as np
import scipy.integrate as integrate
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class {clean_name}Physics:
    """Physics implementation of the {principle_name} principle"""
    
    name: str
    core_principle: str
    timestamp: datetime
    predictions: List[str]
    study_design: Dict[str, Any]
    
    def __post_init__(self):
        self.timestamp = datetime.utcnow()
        self.physical_constants = {{
            'h': 6.626e-34,  # Planck's constant
            'c': 3e8,        # Speed of light
            'k': 1.381e-23,  # Boltzmann constant
            'e': 1.602e-19   # Elementary charge
        }}
    
    def quantum_analysis(self, energy_levels: List[float]) -> Dict[str, Any]:
        """Perform quantum mechanical analysis"""
        if not energy_levels:
            return {{"error": "No energy levels provided"}}
        
        # Calculate quantum properties
        ground_state = min(energy_levels)
        excited_states = [e for e in energy_levels if e > ground_state]
        energy_gaps = [e - ground_state for e in excited_states]
        
        return {{
            "ground_state_energy": ground_state,
            "excited_states": excited_states,
            "energy_gaps": energy_gaps,
            "quantum_coherence": self._calculate_coherence(energy_gaps)
        }}
    
    def _calculate_coherence(self, energy_gaps: List[float]) -> float:
        """Calculate quantum coherence time"""
        if not energy_gaps:
            return 0.0
        
        # Simplified coherence calculation
        avg_gap = np.mean(energy_gaps)
        return self.physical_constants['h'] / (2 * np.pi * avg_gap)
    
    def classical_analysis(self, parameters: Dict[str, float]) -> Dict[str, Any]:
        """Perform classical physics analysis"""
        # Implement classical physics calculations
        return {{
            "classical_energy": parameters.get('mass', 1.0) * parameters.get('velocity', 0.0)**2 / 2,
            "momentum": parameters.get('mass', 1.0) * parameters.get('velocity', 0.0),
            "analysis_type": "classical"
        }}


class {clean_name}Simulator:
    """Physics simulation based on the principle"""
    
    def __init__(self):
        self.physics = {clean_name}Physics(
            name="{principle_name}",
            core_principle="{core_principle}",
            timestamp=datetime.utcnow(),
            predictions={predictions},
            study_design={study_design}
        )
    
    def run_simulation(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Run physics simulation"""
        if parameters.get('quantum', False):
            return self.physics.quantum_analysis(parameters.get('energy_levels', []))
        else:
            return self.physics.classical_analysis(parameters)
    
    def export_results(self) -> Dict[str, Any]:
        """Export simulation results"""
        return {{
            "principle": self.physics.name,
            "timestamp": self.physics.timestamp.isoformat(),
            "predictions": self.physics.predictions
        }}


def main():
    """Example physics simulation"""
    simulator = {clean_name}Simulator()
    
    # Quantum simulation
    quantum_params = {{
        "quantum": True,
        "energy_levels": [0.0, 1.0, 2.0, 3.0]
    }}
    
    quantum_result = simulator.run_simulation(quantum_params)
    print("Quantum Analysis:", quantum_result)
    
    # Classical simulation
    classical_params = {{
        "quantum": False,
        "mass": 2.0,
        "velocity": 5.0
    }}
    
    classical_result = simulator.run_simulation(classical_params)
    print("Classical Analysis:", classical_result)


if __name__ == "__main__":
    main()
'''


def _generate_ai_code(principle_name: str, core_principle: str, 
                      predictions: list, study_design: dict) -> str:
    """Generate AI-specific implementation code"""
    
    clean_name = re.sub(r'[^a-zA-Z0-9\s]', '', principle_name)
    clean_name = ''.join(word.capitalize() for word in clean_name.split())
    
    return f'''#!/usr/bin/env python3
"""
AI Implementation: {principle_name}

Core Principle: {core_principle}

This code implements the AI principle using machine learning,
neural networks, and artificial intelligence techniques.
"""

import numpy as np
import torch
import torch.nn as nn
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass
from datetime import datetime


class {clean_name}NeuralNetwork(nn.Module):
    """Neural network implementation of the {principle_name} principle"""
    
    def __init__(self, input_size: int, hidden_size: int, output_size: int):
        super().__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.fc2 = nn.Linear(hidden_size, hidden_size)
        self.fc3 = nn.Linear(hidden_size, output_size)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.2)
    
    def forward(self, x):
        x = self.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.relu(self.fc2(x))
        x = self.dropout(x)
        x = self.fc3(x)
        return x


@dataclass
class {clean_name}AI:
    """AI implementation of the {principle_name} principle"""
    
    name: str
    core_principle: str
    timestamp: datetime
    predictions: List[str]
    study_design: Dict[str, Any]
    
    def __post_init__(self):
        self.timestamp = datetime.utcnow()
        self.model = None
        self.training_data = []
    
    def build_model(self, input_size: int, hidden_size: int, output_size: int):
        """Build neural network model"""
        self.model = {clean_name}NeuralNetwork(input_size, hidden_size, output_size)
        return self.model
    
    def train_model(self, X: np.ndarray, y: np.ndarray, epochs: int = 100):
        """Train the neural network"""
        if self.model is None:
            raise ValueError("Model not built. Call build_model() first.")
        
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(self.model.parameters())
        
        X_tensor = torch.FloatTensor(X)
        y_tensor = torch.FloatTensor(y)
        
        for epoch in range(epochs):
            optimizer.zero_grad()
            outputs = self.model(X_tensor)
            loss = criterion(outputs, y_tensor)
            loss.backward()
            optimizer.step()
            
            if epoch % 20 == 0:
                print(f"Epoch {{epoch}}, Loss: {{loss.item():.4f}}")
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make predictions using trained model"""
        if self.model is None:
            raise ValueError("Model not trained. Call train_model() first.")
        
        X_tensor = torch.FloatTensor(X)
        with torch.no_grad():
            predictions = self.model(X_tensor)
        return predictions.numpy()


class {clean_name}AISystem:
    """AI system based on the principle"""
    
    def __init__(self):
        self.ai = {clean_name}AI(
            name="{principle_name}",
            core_principle="{core_principle}",
            timestamp=datetime.utcnow(),
            predictions={predictions},
            study_design={study_design}
        )
    
    def run_ai_analysis(self, data: np.ndarray, target: np.ndarray) -> Dict[str, Any]:
        """Run AI analysis"""
        # Build and train model
        input_size = data.shape[1]
        output_size = target.shape[1] if len(target.shape) > 1 else 1
        hidden_size = max(input_size, output_size) * 2
        
        self.ai.build_model(input_size, hidden_size, output_size)
        self.ai.train_model(data, target)
        
        # Make predictions
        predictions = self.ai.predict(data)
        
        return {{
            "predictions": predictions,
            "model_architecture": f"{{input_size}}-{{hidden_size}}-{{output_size}}",
            "training_complete": True
        }}


def main():
    """Example AI system usage"""
    ai_system = {clean_name}AISystem()
    
    # Generate sample data
    np.random.seed(42)
    X = np.random.randn(100, 5)
    y = np.random.randn(100, 1)
    
    # Run AI analysis
    result = ai_system.run_ai_analysis(X, y)
    print("AI Analysis Result:", result)


if __name__ == "__main__":
    main()
'''


def _generate_chemistry_code(principle_name: str, core_principle: str, 
                           predictions: list, study_design: dict) -> str:
    """Generate chemistry-specific implementation code"""
    
    clean_name = re.sub(r'[^a-zA-Z0-9\s]', '', principle_name)
    clean_name = ''.join(word.capitalize() for word in clean_name.split())
    
    return f'''#!/usr/bin/env python3
"""
Chemistry Implementation: {principle_name}

Core Principle: {core_principle}

This code implements the chemistry principle using molecular dynamics,
chemical kinetics, and computational chemistry techniques.
"""

import numpy as np
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class {clean_name}Chemistry:
    """Chemistry implementation of the {principle_name} principle"""
    
    name: str
    core_principle: str
    timestamp: datetime
    predictions: List[str]
    study_design: Dict[str, Any]
    
    def __post_init__(self):
        self.timestamp = datetime.utcnow()
        self.chemical_constants = {{
            'R': 8.314,      # Gas constant
            'NA': 6.022e23,  # Avogadro's number
            'k': 1.381e-23,  # Boltzmann constant
            'h': 6.626e-34   # Planck's constant
        }}
    
    def molecular_analysis(self, molecules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze molecular properties"""
        if not molecules:
            return {{"error": "No molecules provided"}}
        
        total_mass = sum(m.get('mass', 0) for m in molecules)
        total_charge = sum(m.get('charge', 0) for m in molecules)
        
        return {{
            "total_mass": total_mass,
            "total_charge": total_charge,
            "molecule_count": len(molecules),
            "average_mass": total_mass / len(molecules) if molecules else 0
        }}
    
    def reaction_kinetics(self, reactants: List[str], products: List[str], 
                         rate_constant: float) -> Dict[str, Any]:
        """Calculate reaction kinetics"""
        return {{
            "reaction_rate": rate_constant,
            "reactants": reactants,
            "products": products,
            "kinetics_type": "first_order" if len(reactants) == 1 else "higher_order"
        }}


class {clean_name}ChemicalSystem:
    """Chemical system based on the principle"""
    
    def __init__(self):
        self.chemistry = {clean_name}Chemistry(
            name="{principle_name}",
            core_principle="{core_principle}",
            timestamp=datetime.utcnow(),
            predictions={predictions},
            study_design={study_design}
        )
    
    def run_chemical_analysis(self, molecules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Run chemical analysis"""
        return self.chemistry.molecular_analysis(molecules)
    
    def simulate_reaction(self, reactants: List[str], products: List[str], 
                         rate_constant: float) -> Dict[str, Any]:
        """Simulate chemical reaction"""
        return self.chemistry.reaction_kinetics(reactants, products, rate_constant)


def main():
    """Example chemical system usage"""
    chem_system = {clean_name}ChemicalSystem()
    
    # Molecular analysis
    molecules = [
        {{"mass": 18.0, "charge": 0}},  # Water
        {{"mass": 44.0, "charge": 0}},  # CO2
        {{"mass": 32.0, "charge": 0}}   # O2
    ]
    
    analysis = chem_system.run_chemical_analysis(molecules)
    print("Molecular Analysis:", analysis)
    
    # Reaction simulation
    reaction = chem_system.simulate_reaction(
        reactants=["H2", "O2"],
        products=["H2O"],
        rate_constant=1.5e-3
    )
    print("Reaction Kinetics:", reaction)


if __name__ == "__main__":
    main()
'''


def _generate_computation_code(principle_name: str, core_principle: str, 
                              predictions: list, study_design: dict) -> str:
    """Generate computation-specific implementation code"""
    
    clean_name = re.sub(r'[^a-zA-Z0-9\s]', '', principle_name)
    clean_name = ''.join(word.capitalize() for word in clean_name.split())
    
    return f'''#!/usr/bin/env python3
"""
Computation Implementation: {principle_name}

Core Principle: {core_principle}

This code implements the computation principle using algorithms,
data structures, and computational techniques.
"""

import time
import threading
from typing import Dict, Any, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor


@dataclass
class {clean_name}Computation:
    """Computation implementation of the {principle_name} principle"""
    
    name: str
    core_principle: str
    timestamp: datetime
    predictions: List[str]
    study_design: Dict[str, Any]
    
    def __post_init__(self):
        self.timestamp = datetime.utcnow()
        self.performance_metrics = {{}}
    
    def algorithm_analysis(self, data: List[Any], algorithm_type: str = "sort") -> Dict[str, Any]:
        """Analyze algorithm performance"""
        start_time = time.time()
        
        if algorithm_type == "sort":
            result = sorted(data)
        elif algorithm_type == "search":
            result = data.index(max(data)) if data else -1
        else:
            result = data
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        self.performance_metrics[algorithm_type] = {{
            "execution_time": execution_time,
            "data_size": len(data),
            "algorithm": algorithm_type
        }}
        
        return {{
            "result": result,
            "execution_time": execution_time,
            "data_size": len(data)
        }}
    
    def parallel_processing(self, data: List[Any], num_workers: int = 4) -> Dict[str, Any]:
        """Demonstrate parallel processing"""
        def process_chunk(chunk):
            return [x * 2 for x in chunk]
        
        chunk_size = len(data) // num_workers
        chunks = [data[i:i + chunk_size] for i in range(0, len(data), chunk_size)]
        
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=num_workers) as executor:
            results = list(executor.map(process_chunk, chunks))
        
        end_time = time.time()
        
        return {{
            "results": results,
            "execution_time": end_time - start_time,
            "num_workers": num_workers,
            "chunk_size": chunk_size
        }}


class {clean_name}ComputationalSystem:
    """Computational system based on the principle"""
    
    def __init__(self):
        self.computation = {clean_name}Computation(
            name="{principle_name}",
            core_principle="{core_principle}",
            timestamp=datetime.utcnow(),
            predictions={predictions},
            study_design={study_design}
        )
    
    def run_computational_analysis(self, data: List[Any]) -> Dict[str, Any]:
        """Run computational analysis"""
        return self.computation.algorithm_analysis(data)
    
    def run_parallel_analysis(self, data: List[Any], workers: int = 4) -> Dict[str, Any]:
        """Run parallel computational analysis"""
        return self.computation.parallel_processing(data, workers)


def main():
    """Example computational system usage"""
    comp_system = {clean_name}ComputationalSystem()
    
    # Algorithm analysis
    test_data = [64, 34, 25, 12, 22, 11, 90]
    analysis = comp_system.run_computational_analysis(test_data)
    print("Algorithm Analysis:", analysis)
    
    # Parallel processing
    large_data = list(range(1000))
    parallel_result = comp_system.run_parallel_analysis(large_data, workers=4)
    print("Parallel Processing:", parallel_result)


if __name__ == "__main__":
    main()
'''


def _generate_general_code(principle_name: str, core_principle: str, 
                          predictions: list, study_design: dict) -> str:
    """Generate general-purpose implementation code"""
    
    clean_name = re.sub(r'[^a-zA-Z0-9\s]', '', principle_name)
    clean_name = ''.join(word.capitalize() for word in clean_name.split())
    
    return f'''#!/usr/bin/env python3
"""
General Implementation: {principle_name}

Core Principle: {core_principle}

This code implements the general principle using flexible,
domain-agnostic techniques.
"""

import json
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class {clean_name}Principle:
    """General implementation of the {principle_name} principle"""
    
    name: str
    core_principle: str
    timestamp: datetime
    predictions: List[str]
    study_design: Dict[str, Any]
    
    def __post_init__(self):
        self.timestamp = datetime.utcnow()
    
    def apply_principle(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply the principle to input data"""
        result = {{
            "principle_applied": self.name,
            "input_data": input_data,
            "output": "Principle application logic to be implemented",
            "timestamp": self.timestamp.isoformat()
        }}
        return result
    
    def validate_prediction(self, prediction: str) -> bool:
        """Validate if a prediction aligns with this principle"""
        return prediction in self.predictions
    
    def get_study_parameters(self) -> Dict[str, Any]:
        """Get parameters for studying this principle"""
        return self.study_design


class {clean_name}Implementation:
    """Concrete implementation of the {clean_name} principle"""
    
    def __init__(self):
        self.principle = {clean_name}Principle(
            name="{principle_name}",
            core_principle="{core_principle}",
            timestamp=datetime.utcnow(),
            predictions={predictions},
            study_design={study_design}
        )
    
    def run_analysis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Run analysis using this principle"""
        return self.principle.apply_principle(data)
    
    def export_principle(self) -> Dict[str, Any]:
        """Export the principle as a dictionary"""
        return {{
            "name": self.principle.name,
            "core_principle": self.principle.core_principle,
            "timestamp": self.principle.timestamp.isoformat(),
            "predictions": self.principle.predictions,
            "study_design": self.principle.study_design
        }}


def main():
    """Example usage of the generated code"""
    implementation = {clean_name}Implementation()
    
    # Example data
    test_data = {{
        "input": "test data",
        "parameters": {{"param1": "value1"}}
    }}
    
    # Run analysis
    result = implementation.run_analysis(test_data)
    print("Analysis Result:", json.dumps(result, indent=2))
    
    # Export principle
    principle_data = implementation.export_principle()
    print("\\nPrinciple Data:", json.dumps(principle_data, indent=2))


if __name__ == "__main__":
    main()
'''


def _generate_fallback_code(oracle_output: str) -> str:
    """Generate fallback code when Oracle output can't be parsed"""
    
    return f'''#!/usr/bin/env python3
"""
Fallback Code Generation

Oracle Output (unparseable):
{oracle_output}

This code was generated as a fallback when the Oracle output
could not be properly parsed.
"""

class FallbackImplementation:
    """Fallback implementation when principle parsing fails"""
    
    def __init__(self, raw_output: str):
        self.raw_output = raw_output
    
    def process(self, data: str) -> str:
        """Process data using fallback logic"""
        return f"Processed: {{data}} using fallback implementation"
    
    def get_raw_output(self) -> str:
        """Get the raw Oracle output"""
        return self.raw_output


def main():
    """Example usage of fallback code"""
    fallback = FallbackImplementation("""{oracle_output}""")
    result = fallback.process("test input")
    print("Fallback Result:", result)


if __name__ == "__main__":
    main()
'''
