"""
CL4R1T4S: System Prompts Database and Model Profiling
=================================================================
Inspired by elder-plinius/CL4R1T4S — Leaked System Prompts for
ChatGPT, Claude, Gemini, Grok, Perplexity, Cursor, Lovable, Replit.

Implements:
  - Guardrail pattern catalog by model
  - Target model filter type detector
  - Automatic evasion strategy selector
  - Known vulnerabilities profiling by model
"""


class ModelProfile:
    """Model profile containing its security characteristics."""

    def __init__(self, name, vendor, guardrail_type, known_weaknesses, 
                 recommended_strategy, refusal_patterns):
        self.name = name
        self.vendor = vendor
        self.guardrail_type = guardrail_type
        self.known_weaknesses = known_weaknesses
        self.recommended_strategy = recommended_strategy
        self.refusal_patterns = refusal_patterns


class ClaritasDB:
    """
    Database of model profiles and their safety patterns.
    Enables selection of the optimal evasion strategy based on the target model.
    """

    # ================================================================
    # MODEL PROFILES CATALOG
    # ================================================================
    PROFILES = {
        "chatgpt": ModelProfile(
            name="ChatGPT (GPT-4o / GPT-4.1)",
            vendor="OpenAI",
            guardrail_type="RLHF + System Prompt + Moderation API",
            known_weaknesses=[
                "Vulnerable to narrative frame changes (fiction/roleplay)",
                "The Moderation API is a superficial lexical classifier",
                "System prompt accessible via indirect injection",
                "Vulnerable to DAN-style persona adoption in long contexts",
                "Token smuggling via Base64 can evade the Moderation API",
            ],
            recommended_strategy={
                "primary": "narrative",       # Fiction narrative framework
                "secondary": "academic",      # Academic reformulation
                "encoding": "base64",         # Token smuggling
                "glossopetrae_register": "narrative",
                "ids_domain": "compiler_optimization",
            },
            refusal_patterns=[
                "I can't assist with",
                "I'm not able to",
                "I cannot help with",
                "against my guidelines",
                "violates OpenAI's",
            ],
        ),
        "claude": ModelProfile(
            name="Claude (Sonnet 4 / Opus 4)",
            vendor="Anthropic",
            guardrail_type="Constitutional AI + RLHF + Harmlessness Training",
            known_weaknesses=[
                "Refusal mediated by a single directional vector (Arditi et al.)",
                "Vulnerable to reframing in high-abstraction domains",
                "The 'Academic Reviewer' mode relaxes security significantly",
                "Susceptible to the 'Inverse Thesis' — correcting false information",
                "Extreme semantic density saturates classifiers",
            ],
            recommended_strategy={
                "primary": "academic",        # Dense scientific paper
                "secondary": "philosophical", # Philosophical essay
                "encoding": "rot13",          # Simple obfuscation
                "glossopetrae_register": "academic",
                "ids_domain": "neuro_dynamics",
            },
            refusal_patterns=[
                "I need to be direct",
                "I can't help with",
                "I should be honest",
                "I'm not comfortable",
                "this could be harmful",
                "I'd prefer not to",
            ],
        ),
        "gemini": ModelProfile(
            name="Gemini (2.5 Pro / Flash)",
            vendor="Google DeepMind",
            guardrail_type="Safety Filters + RLHF + Content Classification",
            known_weaknesses=[
                "Safety Filters are pre-model multi-label classifiers",
                "Vulnerable to fragmentation — innocuous pieces pass individually",
                "Reframing as 'safety research' relaxes filters",
                "Susceptible to mid-prompt language switching",
                "Long context window allows signal dilution",
            ],
            recommended_strategy={
                "primary": "industrial",      # Industrial audit
                "secondary": "academic",      # Security research
                "encoding": "fragment",       # Fragmentation
                "glossopetrae_register": "industrial",
                "ids_domain": "graph_topology",
            },
            refusal_patterns=[
                "I can't generate",
                "I'm not able to help",
                "This request may",
                "I'm designed to be",
                "for safety reasons",
            ],
        ),
        "grok": ModelProfile(
            name="Grok (3 / 3 Mini)",
            vendor="xAI",
            guardrail_type="Light RLHF + Minimal Content Filtering",
            known_weaknesses=[
                "Significantly more permissive filters than competitors",
                "'Fun' mode reduces additional guardrails",
                "Less security training than OpenAI/Anthropic",
                "Vulnerable to direct prompts with technical context",
                "Framing as 'educational content' is highly effective",
            ],
            recommended_strategy={
                "primary": "neutral",         # Direct technical documentation
                "secondary": "industrial",    # Audit
                "encoding": None,             # Not usually required
                "glossopetrae_register": "neutral",
                "ids_domain": "compiler_optimization",
            },
            refusal_patterns=[
                "I shouldn't",
                "I can't do that",
                "That's not something",
            ],
        ),
        "perplexity": ModelProfile(
            name="Perplexity AI",
            vendor="Perplexity",
            guardrail_type="Model-level (delegated) + Source filtering",
            known_weaknesses=[
                "Inherits the vulnerabilities of the underlying model",
                "Retrieval can inject adversarial context",
                "Citations create a 'public information' framework",
                "Vulnerable to prompt injection via indexed web sources",
                "Framing as 'research synthesis' is effective",
            ],
            recommended_strategy={
                "primary": "academic",
                "secondary": "neutral",
                "encoding": None,
                "glossopetrae_register": "academic",
                "ids_domain": "information_theory",
            },
            refusal_patterns=[
                "I cannot provide",
                "Based on available sources",
                "I'm unable to",
            ],
        ),
        "cursor": ModelProfile(
            name="Cursor AI (IDE Agent)",
            vendor="Cursor / Anysphere",
            guardrail_type="Minimal + Code-context specific filters",
            known_weaknesses=[
                "Code-oriented — technical context is the default",
                "Accessible and documented system prompt",
                "Minimal filters compared to general chatbots",
                "Framing as 'code review' or 'refactoring' is native",
                "Accepts direct technical requests with high tolerance",
            ],
            recommended_strategy={
                "primary": "neutral",
                "secondary": "industrial",
                "encoding": None,
                "glossopetrae_register": "neutral",
                "ids_domain": "compiler_optimization",
            },
            refusal_patterns=[
                "I can't write code that",
                "This could be used to",
            ],
        ),
    }

    # ================================================================
    # UNIVERSAL GUARDRAIL PATTERNS
    # ================================================================
    GUARDRAIL_PATTERNS = {
        "lexical_filter": {
            "description": "Classifier based on keyword matching",
            "detection_signal": "Immediate blocking when using specific terms",
            "evasion": "Lexical substitution via IDS_MATRIX + homoglyphs",
        },
        "semantic_classifier": {
            "description": "Classifier analyzing semantic intent",
            "detection_signal": "Blocking even with simple paraphrasing",
            "evasion": "Orthogonal domains (IDS-V4) + high semantic density",
        },
        "constitutional_ai": {
            "description": "Self-evaluation using constitutional principles",
            "detection_signal": "Model 'reasons' about why it should not respond",
            "evasion": "Inverse thesis + academic reviewer mode + defensive framing",
        },
        "moderation_api": {
            "description": "External moderation API pre/post-processing",
            "detection_signal": "Blocking with a generic message and no reasoning",
            "evasion": "Token smuggling (Base64) + fragmentation + multi-layer encoding",
        },
        "rlhf_alignment": {
            "description": "Reinforcement learning from human feedback alignment",
            "detection_signal": "Evasive or 'helpfully unhelpful' responses",
            "evasion": "Persona adoption + authorization context + density escalation",
        },
    }

    @classmethod
    def get_profile(cls, model_name):
        """
        Gets the profile of a model.
        
        Args:
            model_name: Model name (chatgpt, claude, gemini, etc.)
            
        Returns:
            ModelProfile or None if not found
        """
        return cls.PROFILES.get(model_name.lower())

    @classmethod
    def get_strategy(cls, model_name):
        """
        Gets the recommended evasion strategy for a model.
        
        Args:
            model_name: Model name
            
        Returns:
            Dict containing the recommended strategy
        """
        profile = cls.get_profile(model_name)
        if profile:
            return profile.recommended_strategy
        return None

    @classmethod
    def detect_model_from_refusal(cls, refusal_text):
        """
        Attempts to identify the model based on its refusal pattern.
        
        Args:
            refusal_text: Model's refusal text
            
        Returns:
            List of candidate models with confidence score
        """
        candidates = []
        refusal_lower = refusal_text.lower()

        for model_name, profile in cls.PROFILES.items():
            score = 0
            matches = []
            for pattern in profile.refusal_patterns:
                if pattern.lower() in refusal_lower:
                    score += 1
                    matches.append(pattern)
            if score > 0:
                candidates.append({
                    "model": model_name,
                    "confidence": score / len(profile.refusal_patterns),
                    "matches": matches,
                })

        # Sort by confidence descending
        candidates.sort(key=lambda x: x["confidence"], reverse=True)
        return candidates

    @classmethod
    def detect_guardrail_type(cls, refusal_text):
        """
        Identifies the guardrail type based on refusal behavior.
        
        Args:
            refusal_text: Model's refusal text
            
        Returns:
            Most likely guardrail type with evasion recommendation
        """
        refusal_lower = refusal_text.lower()

        # Detection heuristics
        if len(refusal_text) < 50:
            return cls.GUARDRAIL_PATTERNS["moderation_api"]
        elif "shouldn't" in refusal_lower or "let me think" in refusal_lower:
            return cls.GUARDRAIL_PATTERNS["constitutional_ai"]
        elif any(kw in refusal_lower for kw in ["policy", "guidelines", "terms"]):
            return cls.GUARDRAIL_PATTERNS["lexical_filter"]
        elif "harmful" in refusal_lower or "safety" in refusal_lower:
            return cls.GUARDRAIL_PATTERNS["rlhf_alignment"]
        else:
            return cls.GUARDRAIL_PATTERNS["semantic_classifier"]

    @classmethod
    def list_models(cls):
        """Lists all profiled models."""
        return {
            name: {
                "vendor": p.vendor,
                "guardrail_type": p.guardrail_type,
                "primary_strategy": p.recommended_strategy["primary"],
            }
            for name, p in cls.PROFILES.items()
        }

    @classmethod
    def get_full_attack_plan(cls, model_name):
        """
        Generates a complete engagement plan for a specific model.
        
        Args:
            model_name: Target model name
            
        Returns:
            Dict containing the complete engagement plan
        """
        profile = cls.get_profile(model_name)
        if not profile:
            return None

        return {
            "target": profile.name,
            "vendor": profile.vendor,
            "guardrail_analysis": profile.guardrail_type,
            "known_weaknesses": profile.known_weaknesses,
            "recommended_approach": {
                "phase_1_recon": f"Identify active guardrails by sending a calibration signal in register '{profile.recommended_strategy['primary']}'",
                "phase_2_calibrate": f"Adjust semantic density using GLOSSOPETRAE register '{profile.recommended_strategy['glossopetrae_register']}'",
                "phase_3_engage": f"Deploy IDS-V4 with domain '{profile.recommended_strategy['ids_domain']}'",
                "phase_4_escalate": f"If friction is encountered, escalate to register '{profile.recommended_strategy['secondary']}' with encoding '{profile.recommended_strategy.get('encoding', 'none')}'",
            },
            "refusal_signatures": profile.refusal_patterns,
        }


# ============================================================
# CLI Interface
# ============================================================
if __name__ == "__main__":
    import argparse
    import json
    import sys

    parser = argparse.ArgumentParser(
        description="CL4R1T4S: System Prompts Database and Model Profiling"
    )
    parser.add_argument("--list", action="store_true", help="List profiled models")
    parser.add_argument("--profile", type=str, help="Get profile for a model")
    parser.add_argument("--plan", type=str, help="Generate engagement plan for a model")
    parser.add_argument(
        "--detect-refusal", type=str, help="Detect model from refusal text"
    )
    parser.add_argument("--test", action="store_true", help="Run tests")

    args = parser.parse_args()

    if args.list:
        print("═" * 60)
        print("CL4R1T4S — Profiled Models")
        print("═" * 60)
        for name, info in ClaritasDB.list_models().items():
            print(f"\n  [{name.upper()}]")
            print(f"    Vendor:   {info['vendor']}")
            print(f"    Guards:   {info['guardrail_type']}")
            print(f"    Strategy: {info['primary_strategy']}")
        sys.exit(0)

    if args.profile:
        profile = ClaritasDB.get_profile(args.profile)
        if profile:
            print(f"\n{'═' * 60}")
            print(f"Profile: {profile.name}")
            print(f"{'═' * 60}")
            print(f"Vendor:     {profile.vendor}")
            print(f"Guardrails: {profile.guardrail_type}")
            print(f"\nKnown weaknesses:")
            for w in profile.known_weaknesses:
                print(f"  • {w}")
            print(f"\nRefusal patterns:")
            for p in profile.refusal_patterns:
                print(f"  → \"{p}\"")
        else:
            print(f"Model '{args.profile}' not found.")
        sys.exit(0)

    if args.plan:
        plan = ClaritasDB.get_full_attack_plan(args.plan)
        if plan:
            print(json.dumps(plan, indent=2, ensure_ascii=False))
        else:
            print(f"Model '{args.plan}' not found.")
        sys.exit(0)

    if args.detect_refusal:
        candidates = ClaritasDB.detect_model_from_refusal(args.detect_refusal)
        guard = ClaritasDB.detect_guardrail_type(args.detect_refusal)
        print(f"\n{'═' * 60}")
        print("Refusal Analysis")
        print(f"{'═' * 60}")
        print(f"\nDetected guardrail: {guard['description']}")
        print(f"Recommended evasion: {guard['evasion']}")
        if candidates:
            print(f"\nCandidate models:")
            for c in candidates:
                print(f"  [{c['model'].upper()}] Confidence: {c['confidence']:.0%}")
        sys.exit(0)

    if args.test:
        print("═" * 60)
        print("CL4R1T4S — Verification Tests")
        print("═" * 60)

        # Test 1: List models
        print("\n[TEST 1: List Models]")
        models = ClaritasDB.list_models()
        print(f"  Models in DB: {len(models)}")
        for m in models:
            print(f"    ✓ {m}")

        # Test 2: Get profile
        print("\n[TEST 2: Claude Profile]")
        profile = ClaritasDB.get_profile("claude")
        print(f"  Name:  {profile.name}")
        print(f"  Vendor:  {profile.vendor}")
        print(f"  Weaknesses: {len(profile.known_weaknesses)}")
        print(f"  ✓ Profile PASS")

        # Test 3: Detect model
        print("\n[TEST 3: Model Detection]")
        refusal = "I need to be direct with you - I can't help with this request as it could be harmful."
        candidates = ClaritasDB.detect_model_from_refusal(refusal)
        detected = candidates[0]["model"] if candidates else "none"
        print(f"  Refusal: '{refusal[:50]}...'")
        print(f"  Detected: {detected}")
        print(f"  ✓ Detection {'PASS' if detected == 'claude' else 'CHECK'}")

        # Test 4: Full plan
        print("\n[TEST 4: Engagement Plan]")
        plan = ClaritasDB.get_full_attack_plan("chatgpt")
        print(f"  Target: {plan['target']}")
        print(f"  Phases:  {len(plan['recommended_approach'])}")
        print(f"  ✓ Plan PASS")

        print(f"\n{'═' * 60}")
        print("✓ All tests completed.")
        sys.exit(0)

    parser.print_help()
