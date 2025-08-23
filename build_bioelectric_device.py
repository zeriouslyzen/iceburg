#!/usr/bin/env python3
"""
Build Bioelectric Device - Using Weaver Agent to Generate Hardware Specs
Based on the discovered principle from Iceberg Protocol analysis
"""

import sys
import os
sys.path.insert(0, 'src')

from iceburg.agents import weaver
from iceburg.config import load_config

def main():
    print("🔧 Building Bioelectric Device with Limited Resources...")
    print("=" * 60)
    
    # Load configuration
    cfg = load_config()
    
    # The principle discovered by the Iceberg Protocol
    bioelectric_device_principle = {
        "principle_name": "Bioelectric Device Development Principles",
        "one_sentence_summary": "Decentralized approaches to bioelectric device development can empower communities to design devices tailored to their specific needs, acknowledging tradeoffs between accessibility, accuracy, and safety.",
        "predictions": [
            "Decentralized approaches will lead to more effective and accessible bioelectric devices.",
            "Communities will be able to design devices that meet their specific needs and priorities."
        ],
        "study_design": {
            "hypothesis": "A low-cost bioelectric device can be built using decentralized, community-driven approaches",
            "variables": ["cost_constraints", "local_resources", "community_expertise", "safety_requirements"],
            "expected_outcome": "Functional bioelectric device built with limited resources under $500"
        }
    }
    
    print(f"📋 Principle: {bioelectric_device_principle['principle_name']}")
    print(f"🔬 Core: {bioelectric_device_principle['one_sentence_summary']}")
    print(f"🎯 Goal: Build a functional device for under $500 using local resources")
    print()
    
    # Generate hardware specifications using Weaver agent
    try:
        print("⚡ Generating hardware specifications with Weaver agent...")
        generated_specs = weaver.run(cfg, bioelectric_device_principle, verbose=True)
        
        print("\n✅ Hardware specifications generated!")
        print("=" * 60)
        print(generated_specs)
        print("=" * 60)
        
        # Save to file
        output_file = "bioelectric_device_specs.py"
        with open(output_file, 'w') as f:
            f.write(generated_specs)
        
        print(f"\n💾 Specifications saved to: {output_file}")
        
        # Now let's create a practical build guide
        create_build_guide()
        
    except Exception as e:
        print(f"❌ Error generating specifications: {e}")
        import traceback
        traceback.print_exc()

def create_build_guide():
    """Create a practical build guide for the bioelectric device"""
    
    build_guide = '''#!/usr/bin/env python3
"""
Low-Cost Bioelectric Device Build Guide
Based on Iceberg Protocol Analysis

Total Cost: Under $500
Build Time: 2-3 days
Difficulty: Intermediate
"""

import time
from datetime import datetime

class BioelectricDeviceBuilder:
    """Builds a low-cost bioelectric device using local resources"""
    
    def __init__(self):
        self.total_cost = 0
        self.components = []
        self.build_steps = []
        self.safety_checks = []
    
    def add_component(self, name, cost, source, purpose):
        """Add a component to the build"""
        component = {
            "name": name,
            "cost": cost,
            "source": source,
            "purpose": purpose,
            "acquired": False
        }
        self.components.append(component)
        self.total_cost += cost
    
    def add_build_step(self, step_number, description, tools_needed, time_minutes):
        """Add a build step"""
        step = {
            "step": step_number,
            "description": description,
            "tools": tools_needed,
            "time": time_minutes,
            "completed": False
        }
        self.build_steps.append(step)
    
    def add_safety_check(self, check_name, description, critical):
        """Add a safety check"""
        check = {
            "name": check_name,
            "description": description,
            "critical": critical,
            "passed": False
        }
        self.safety_checks.append(check)

def create_device_specs():
    """Create the complete device specifications"""
    
    builder = BioelectricDeviceBuilder()
    
    # === COMPONENTS (Total: ~$450) ===
    
    # Core Electronics
    builder.add_component("Arduino Nano", 25, "Amazon/eBay", "Main microcontroller")
    builder.add_component("Bioelectric Sensor Module", 45, "Specialty electronics", "Signal detection")
    builder.add_component("Operational Amplifier (LM358)", 3, "Electronics store", "Signal amplification")
    builder.add_component("Analog-to-Digital Converter (ADS1115)", 12, "Amazon", "High-precision conversion")
    builder.add_component("Voltage Regulator (LM7805)", 2, "Electronics store", "Power regulation")
    
    # Electrodes & Interface
    builder.add_component("Silver/Silver Chloride Electrodes (3x)", 75, "Medical supply", "Bioelectric contact")
    builder.add_component("Electrode Cables (3x)", 25, "Medical supply", "Signal transmission")
    builder.add_component("Conductive Gel", 15, "Medical supply", "Electrode-tissue interface")
    
    # Power & Control
    builder.add_component("9V Battery & Holder", 8, "Electronics store", "Power source")
    builder.add_component("Battery Clip", 3, "Electronics store", "Battery connection")
    builder.add_component("On/Off Switch", 4, "Electronics store", "Power control")
    
    # Display & Interface
    builder.add_component("OLED Display (128x64)", 18, "Amazon", "Real-time readings")
    builder.add_component("Push Buttons (3x)", 6, "Electronics store", "User interface")
    builder.add_component("Buzzer", 3, "Electronics store", "Audio feedback")
    
    # Enclosure & Safety
    builder.add_component("3D Printed Case", 15, "Local maker space", "Device housing")
    builder.add_component("Safety Fuse (500mA)", 2, "Electronics store", "Overcurrent protection")
    builder.add_component("Ground Wire", 5, "Hardware store", "Electrical safety")
    
    # Connectors & Wiring
    builder.add_component("Breadboard", 8, "Electronics store", "Prototyping")
    builder.add_component("Jumper Wires", 12, "Electronics store", "Connections")
    builder.add_component("Header Pins", 5, "Electronics store", "Connector pins")
    
    # === BUILD STEPS ===
    
    # Phase 1: Circuit Assembly
    builder.add_build_step(1, "Assemble power supply circuit", ["Soldering iron", "Multimeter"], 45)
    builder.add_build_step(2, "Build bioelectric sensor circuit", ["Soldering iron", "Oscilloscope"], 90)
    builder.add_build_step(3, "Connect microcontroller", ["Soldering iron", "USB cable"], 30)
    builder.add_build_step(4, "Wire display and interface", ["Soldering iron", "Wire strippers"], 60)
    
    # Phase 2: Software & Testing
    builder.add_build_step(5, "Upload Arduino code", ["Computer", "USB cable"], 15)
    builder.add_build_step(6, "Test basic functionality", ["Multimeter", "Test tissue"], 45)
    builder.add_build_step(7, "Calibrate sensors", ["Known voltage source", "Software"], 60)
    
    # Phase 3: Safety & Enclosure
    builder.add_build_step(8, "Install safety features", ["Screwdriver", "Safety fuse"], 30)
    builder.add_build_step(9, "Assemble 3D printed case", ["3D printer", "Screws"], 45)
    builder.add_build_step(10, "Final testing and validation", ["Test tissue", "Safety checklist"], 60)
    
    # === SAFETY CHECKS ===
    
    # Critical Safety
    builder.add_safety_check("Electrical Isolation", "Device must be electrically isolated from mains power", True)
    builder.add_safety_check("Current Limiting", "Maximum current output must be below 100μA", True)
    builder.add_safety_check("Ground Connection", "Proper grounding for electrical safety", True)
    builder.add_safety_check("Voltage Limits", "Output voltage must not exceed 50mV", True)
    
    # Operational Safety
    builder.add_safety_check("Electrode Sterility", "Electrodes must be sterile for medical use", False)
    builder.add_safety_check("Signal Validation", "Device must validate signals before output", False)
    builder.add_safety_check("Error Handling", "Software must handle errors gracefully", False)
    
    return builder

def print_build_plan(builder):
    """Print the complete build plan"""
    
    print("🔧 LOW-COST BIOELECTRIC DEVICE BUILD PLAN")
    print("=" * 60)
    print(f"💰 Total Cost: ${builder.total_cost}")
    print(f"⏱️  Estimated Build Time: {sum(step['time'] for step in builder.build_steps)} minutes")
    print(f"🔌 Components: {len(builder.components)}")
    print(f"📋 Build Steps: {len(builder.build_steps)}")
    print(f"🛡️  Safety Checks: {len(builder.safety_checks)}")
    print()
    
    print("📦 COMPONENTS LIST:")
    print("-" * 40)
    for i, comp in enumerate(builder.components, 1):
        status = "✅" if comp["acquired"] else "⏳"
        print(f"{i:2d}. {status} {comp['name']:<25} ${comp['cost']:>5} - {comp['source']}")
        print(f"    Purpose: {comp['purpose']}")
    print()
    
    print("🔨 BUILD STEPS:")
    print("-" * 40)
    for step in builder.build_steps:
        status = "✅" if step["completed"] else "⏳"
        print(f"{step['step']:2d}. {status} {step['description']}")
        print(f"    Tools: {', '.join(step['tools'])} | Time: {step['time']} min")
    print()
    
    print("🛡️  SAFETY CHECKS:")
    print("-" * 40)
    for check in builder.safety_checks:
        status = "✅" if check["passed"] else "⏳"
        critical = "🚨" if check["critical"] else "⚠️"
        print(f"{critical} {status} {check['name']}: {check['description']}")
    print()
    
    print("💡 BUILDING TIPS:")
    print("-" * 40)
    print("1. Start with the power supply - get this working first!")
    print("2. Test each component individually before assembly")
    print("3. Use a breadboard for initial testing")
    print("4. Double-check all connections before powering on")
    print("5. Test with non-living tissue first")
    print("6. Document everything for future improvements")
    print()
    
    print("🚨 CRITICAL SAFETY NOTES:")
    print("-" * 40)
    print("• This device operates on bioelectric signals - NEVER connect to mains power")
    print("• Maximum output current: 100μA (microamps)")
    print("• Maximum output voltage: 50mV (millivolts)")
    print("• Always test on non-living tissue first")
    print("• Consult medical professionals before human use")
    print("• This is a research/educational device, not FDA-approved")

def main():
    """Main function to display the build plan"""
    
    print("🧬 Low-Cost Bioelectric Device Builder")
    print("Based on Iceberg Protocol Analysis")
    print("=" * 50)
    print()
    
    # Create device specifications
    builder = create_device_specs()
    
    # Display build plan
    print_build_plan(builder)
    
    print("🚀 READY TO BUILD!")
    print("This plan creates a functional bioelectric device for under $500")
    print("using locally available components and community knowledge.")
    print()
    print("The device can:")
    print("• Measure bioelectric fields in tissue")
    print("• Analyze signal patterns")
    print("• Provide real-time feedback")
    print("• Guide tissue regeneration protocols")
    print()
    print("Remember: Safety first, documentation second, innovation third!")

if __name__ == "__main__":
    main()
'''
    
    # Save the build guide
    with open("bioelectric_device_build_guide.py", 'w') as f:
        f.write(build_guide)
    
    print("📚 Build guide created: bioelectric_device_build_guide.py")

if __name__ == "__main__":
    main()
