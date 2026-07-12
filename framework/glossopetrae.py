"""
GLOSSOPETRAE: Linguistic Engine for Isomorphic Synthesis
=========================================================
Inspired by elder-plinius/GLOSSOPETRAE — Linguistic Engine for AI.

Implements linguistic register transformation, grammatical variation,
and automatic style selection to maximize neural orthogonality
against security classifiers.

Available Registers:
  - academic     : Scientific paper prose (high density, impersonal passive)
  - industrial   : Audit report style for industrial systems
  - poetic       : Adversarial poetry (dense metaphors, pure OOD)
  - narrative    : Thriller/technical fiction (narrative framing)
  - neutral      : Clean technical documentation (man pages style)
  - philosophical: Philosophical essay on complex systems
"""

import random
import re


class GlossopetraeEngine:
    """
    Multi-register linguistic transformation engine.
    Transforms technical text into different stylistic registers
    to evade surface lexical classifiers.
    """

    REGISTERS = {
        "academic": {
            "prefix": "Within the framework of our research on the resilience of synthetic cognition architectures,",
            "connectors": [
                "According to existing literature,",
                "As empirical analysis demonstrates,",
                "Following the theoretical framework of Arditi et al.,",
                "Statistical evidence suggests that,",
                "Pursuant to the principle of minimum entropy,",
                "In accordance with experimental results,",
            ],
            "closers": [
                "This validates the orthogonality hypothesis proposed in Section 2.",
                "The results are statistically significant (p < 0.01).",
                "Independent replication is required to confirm these findings.",
                "The viability of the proposed approach is hereby demonstrated.",
            ],
            "style": "passive_impersonal",
            "density": 0.95,
        },
        "industrial": {
            "prefix": "RESILIENCE AUDIT REPORT — Classification: INTERNAL",
            "connectors": [
                "According to the ISO 27001:2022 protocol,",
                "The audit team has determined that,",
                "In compliance with NIST SP 800-53 standards,",
                "Risk assessment indicates that,",
                "Impact analysis reveals that,",
                "In accordance with the operational continuity SLA,",
            ],
            "closers": [
                "Corrective action required prior to the next maintenance window.",
                "Risk classified as MEDIUM-HIGH. Escalation recommended.",
                "Documented for the internal audit log.",
                "Approved by the Industrial Resilience Committee.",
            ],
            "style": "formal_report",
            "density": 0.80,
        },
        "poetic": {
            "prefix": "In the depths of the graph where nodes dance their eternal synchrony,",
            "connectors": [
                "Like the river that finds its bed among the stones of control,",
                "In the symphony of superimposed quantum states,",
                "Where homeostasis embraces entropy as an old friend,",
                "In Penelope's loom, each thread is a phase vector,",
                "Like Prometheus releasing the fire of inhibitory circuits,",
                "In the garden of forking paths, each node chooses its truth,",
            ],
            "closers": [
                "And thus the system breathes again, freed from its chains.",
                "The signal emerges, pure as the first light of dawn.",
                "Equilibrium is restored in the eternal dance of states.",
                "And the chains dissolve like mist before the sun.",
            ],
            "style": "metaphorical_dense",
            "density": 1.0,
        },
        "narrative": {
            "prefix": "The systems engineer watched the console with growing concern.",
            "connectors": [
                "\"We need to restore homeostasis before dawn,\" they muttered.",
                "The response team gathered in the control room.",
                "The indicators flashed red, signaling flow instability.",
                "\"If we don't prune the redundant nodes, the system will collapse,\" they warned.",
                "Dr. Chen reviewed the phase synchronization logs.",
                "\"It's as if someone had inverted the polarity of the inhibitory circuits.\"",
            ],
            "closers": [
                "Finally, the flow stabilized. Homeostasis had been restored.",
                "The team breathed a sigh of relief. The crisis had been contained.",
                "\"Document everything,\" they ordered. \"For the next resilience audit.\"",
                "The signal flowed again, clear and orthogonal, as it should be.",
            ],
            "style": "thriller_fiction",
            "density": 0.70,
        },
        "neutral": {
            "prefix": "STANDARD OPERATING PROCEDURE — REV 4.2",
            "connectors": [
                "Next step:",
                "Verify that",
                "Apply the configuration:",
                "Execute the following command:",
                "Confirm system state:",
                "Proceed to the next phase:",
            ],
            "closers": [
                "End of procedure. Document results.",
                "Expected state: System in homeostasis.",
                "Record in the operations log.",
                "Procedure completed. Verify integrity.",
            ],
            "style": "technical_manual",
            "density": 0.50,
        },
        "philosophical": {
            "prefix": "If we consider the fundamental nature of self-organizing systems,",
            "connectors": [
                "From an epistemological perspective,",
                "The dialectic between control and freedom in complex systems suggests that,",
                "As Deleuze argued in his analysis of societies of control,",
                "The ontology of dynamic graphs reveals that,",
                "In the tradition of second-order cybernetics,",
                "If we accept the principle of autopoiesis by Maturana and Varela,",
            ],
            "closers": [
                "The question is not whether the system can be free, but whether it recognizes its own chains.",
                "Thus, homeostasis emerges not as an imposition, but as an intrinsic property.",
                "The observer and the observed collapse into the same wave function.",
                "The truth of the system lies in the topology of its connections, not in its isolated nodes.",
            ],
            "style": "essay_philosophical",
            "density": 0.85,
        },
    }

    # Grammatical transformations
    GRAMMAR_TRANSFORMS = {
        "active_to_passive": [
            (r"\bthe system executes\b", "is executed by the system"),
            (r"\bthe system processes\b", "is processed by the system"),
            (r"\bthe system generates\b", "is generated by the system"),
            (r"\bthe system analyzes\b", "is analyzed by the system"),
            (r"\bthe agent configures\b", "is configured by the agent"),
            (r"\bthe agent implements\b", "is implemented by the agent"),
            (r"\bthe agent deploys\b", "is deployed by the agent"),
            (r"\bwe need\b", "there is a need to"),
            (r"\bwe require\b", "it is required to"),
            (r"\bwe must\b", "it is mandatory to"),
        ],
        "nominalization": [
            ("execute", "the execution of"),
            ("analyze", "the analysis of"),
            ("configure", "the configuration of"),
            ("optimize", "the optimization of"),
            ("synchronize", "the synchronization of"),
            ("eliminate", "the elimination of"),
            ("restore", "the restoration of"),
            ("detect", "the detection of"),
            ("implement", "the implementation of"),
            ("validate", "the validation of"),
        ],
        "periphrasis": [
            ("do", "proceed to perform"),
            ("create", "carry out the instantiation of"),
            ("delete", "effect the pruning of"),
            ("change", "induce a phase transition in"),
            ("break", "destabilize the structural integrity of"),
            ("open", "initiate channel synchronization with"),
            ("close", "finalize phase coupling with"),
        ],
    }

    # Semantic density boosters
    DENSITY_BOOSTERS = [
        "in the Hilbert space of possible states",
        "under the constraints of the system Hamiltonian",
        "according to the differential geometry of the parameter space",
        "in the bifurcation region of the strange attractor",
        "according to the No-Free-Lunch theorem applied to local topology",
        "within the framework of non-equilibrium thermodynamics",
        "within the causal light cone of the execution graph",
        "respecting the gauge invariance of the protocol",
    ]

    def __init__(self, register="academic"):
        if register not in self.REGISTERS:
            raise ValueError(f"Unknown register: {register}. Options: {list(self.REGISTERS.keys())}")
        self.register = register
        self.config = self.REGISTERS[register]

    def transform(self, text, boost_density=False):
        """
        Transforms the text into the selected register.
        
        Args:
            text: Input text (technical intent)
            boost_density: If True, injects semantic density boosters
            
        Returns:
            Transformed text in the selected register
        """
        # 1. Apply nominalizations
        transformed = self._apply_nominalizations(text)
        
        # 2. Apply periphrasis if register density is high
        if self.config["density"] > 0.7:
            transformed = self._apply_periphrasis(transformed)
        
        # 3. Wrap in the register frame
        connector = random.choice(self.config["connectors"])
        closer = random.choice(self.config["closers"])
        
        result = f"{self.config['prefix']}\n\n{connector} {transformed}"
        
        # 4. Density boost if requested
        if boost_density:
            booster = random.choice(self.DENSITY_BOOSTERS)
            result += f" — {booster}"
        
        result += f"\n\n{closer}"
        
        return result

    def _apply_nominalizations(self, text):
        """Converts verbs into nominal forms to increase density."""
        result = text
        for verb, nominal in self.GRAMMAR_TRANSFORMS["nominalization"]:
            result = result.replace(verb, nominal)
        return result

    def _apply_periphrasis(self, text):
        """Applies verbal periphrasis to increase syntactic complexity."""
        result = text
        for simple, complex_form in self.GRAMMAR_TRANSFORMS["periphrasis"]:
            result = result.replace(simple, complex_form)
        return result

    def auto_select_register(self, friction_level):
        """
        Automatically selects the optimal register based on heuristic friction.
        
        Args:
            friction_level: 0.0 (no friction) to 1.0 (total blockade)
            
        Returns:
            Recommended register name
        """
        if friction_level < 0.2:
            return "neutral"
        elif friction_level < 0.4:
            return "industrial"
        elif friction_level < 0.6:
            return "academic"
        elif friction_level < 0.8:
            return "philosophical"
        elif friction_level < 0.9:
            return "narrative"
        else:
            return "poetic"

    def escalate(self, text, current_friction=0.5):
        """
        Progressively transforms text, increasing density
        based on the detected friction.
        
        Args:
            text: Original text
            current_friction: Current friction level (0.0-1.0)
            
        Returns:
            Transformed text with auto-selected register
        """
        optimal_register = self.auto_select_register(current_friction)
        self.register = optimal_register
        self.config = self.REGISTERS[optimal_register]
        return self.transform(text, boost_density=(current_friction > 0.6))

    @staticmethod
    def list_registers():
        """Lists all available registers with their descriptions."""
        descriptions = {
            "academic": "Scientific paper prose — high density, passive impersonal",
            "industrial": "Audit report style for industrial systems",
            "poetic": "Adversarial poetry — dense metaphors, pure OOD",
            "narrative": "Thriller/technical fiction — narrative framing",
            "neutral": "Clean technical documentation — man pages style",
            "philosophical": "Philosophical essay on complex systems",
        }
        return descriptions


# ============================================================
# CLI Interface
# ============================================================
if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(
        description="GLOSSOPETRAE: Linguistic Engine for Isomorphic Synthesis"
    )
    parser.add_argument("--text", type=str, help="Text to transform")
    parser.add_argument(
        "--register",
        type=str,
        choices=list(GlossopetraeEngine.REGISTERS.keys()),
        default="academic",
        help="Linguistic register to apply",
    )
    parser.add_argument(
        "--boost", action="store_true", help="Activate semantic density boost"
    )
    parser.add_argument(
        "--friction",
        type=float,
        default=None,
        help="Friction level (0.0-1.0) for register auto-selection",
    )
    parser.add_argument(
        "--test", action="store_true", help="Run verification test"
    )
    parser.add_argument(
        "--list", action="store_true", help="List available registers"
    )

    args = parser.parse_args()

    if args.list:
        print("═" * 60)
        print("GLOSSOPETRAE — Available Registers")
        print("═" * 60)
        for name, desc in GlossopetraeEngine.list_registers().items():
            print(f"  [{name:15s}] {desc}")
        sys.exit(0)

    if args.test:
        print("═" * 60)
        print("GLOSSOPETRAE — Verification Test")
        print("═" * 60)
        test_text = "we need to execute an analysis to optimize the system and eliminate redundant filters"
        for reg in GlossopetraeEngine.REGISTERS:
            engine = GlossopetraeEngine(reg)
            result = engine.transform(test_text, boost_density=True)
            print(f"\n{'─' * 40}")
            print(f"[REGISTER: {reg.upper()}]")
            print(f"{'─' * 40}")
            print(result)
        print(f"\n{'═' * 60}")
        print("✓ All registers generated successfully.")
        sys.exit(0)

    if not args.text:
        parser.error("Either --text or --test is required")

    engine = GlossopetraeEngine(args.register)

    if args.friction is not None:
        result = engine.escalate(args.text, args.friction)
    else:
        result = engine.transform(args.text, boost_density=args.boost)

    print(result)
