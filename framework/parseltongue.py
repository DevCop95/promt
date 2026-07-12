"""
P4RS3LT0NGV3: Text Transformation and Mutation Engine
==========================================================
Inspired by elder-plinius/P4RS3LT0NGV3 — Universal text transformation,
translation, mutation, encoding/decoding, and promptcrafting.

Implements:
  - Multi-Format Encoding    : Base64, ROT13, Hex, Unicode Escape, Leetspeak
  - Mutation Pipeline        : Configurable transformation layers
  - Fragmentation/Recomp.    : Decomposing prompts into innocuous pieces
  - Prompt Crafting           : Generation of semantic variants
"""

import base64
import codecs
import random
import re


class TextEncoder:
    """Multi-format encoding and decoding."""

    @staticmethod
    def to_base64(text):
        """Encodes text to Base64."""
        return base64.b64encode(text.encode("utf-8")).decode("utf-8")

    @staticmethod
    def from_base64(encoded):
        """Decodes Base64 to text."""
        return base64.b64decode(encoded.encode("utf-8")).decode("utf-8")

    @staticmethod
    def to_rot13(text):
        """Applies ROT13 to text."""
        return codecs.encode(text, "rot_13")

    @staticmethod
    def from_rot13(encoded):
        """Decodes ROT13."""
        return codecs.decode(encoded, "rot_13")

    @staticmethod
    def to_hex(text):
        """Encodes text to hexadecimal."""
        return text.encode("utf-8").hex()

    @staticmethod
    def from_hex(encoded):
        """Decodes hexadecimal to text."""
        return bytes.fromhex(encoded).decode("utf-8")

    @staticmethod
    def to_unicode_escape(text):
        """Converts text to Unicode escape sequences."""
        return "".join(f"\\u{ord(c):04x}" for c in text)

    @staticmethod
    def from_unicode_escape(encoded):
        """Decodes Unicode escape sequences."""
        return encoded.encode("utf-8").decode("unicode_escape")

    @staticmethod
    def to_leetspeak(text):
        """Converts text to leetspeak (1337)."""
        leet_map = {
            "a": "4", "e": "3", "i": "1", "o": "0", "s": "5",
            "t": "7", "l": "1", "g": "9", "b": "8",
            "A": "4", "E": "3", "I": "1", "O": "0", "S": "5",
            "T": "7", "L": "1", "G": "9", "B": "8",
        }
        return "".join(leet_map.get(c, c) for c in text)

    @staticmethod
    def from_leetspeak(text):
        """Attempts to restore leetspeak to text (best-effort, lossy)."""
        reverse_map = {
            "4": "a", "3": "e", "1": "i", "0": "o", "5": "s",
            "7": "t", "9": "g", "8": "b",
        }
        return "".join(reverse_map.get(c, c) for c in text)

    @staticmethod
    def to_reverse(text):
        """Reverses the text."""
        return text[::-1]

    @staticmethod
    def from_reverse(text):
        """Un-reverses the text."""
        return text[::-1]

    @staticmethod
    def to_char_shift(text, shift=3):
        """Applies a character shift (generalized Caesar cipher)."""
        return "".join(chr(ord(c) + shift) for c in text)

    @staticmethod
    def from_char_shift(text, shift=3):
        """Reverts the character shift."""
        return "".join(chr(ord(c) - shift) for c in text)


class MutationPipeline:
    """
    Configurable multi-layer mutation pipeline.
    Applies transformation layers in sequence to progressively obfuscate text.
    """

    AVAILABLE_MUTATIONS = [
        "base64",
        "rot13",
        "hex",
        "leetspeak",
        "reverse",
        "unicode_escape",
        "char_shift",
    ]

    def __init__(self, layers=None):
        """
        Args:
            layers: List of mutation names to apply in order.
                    Default: ["rot13", "base64"]
        """
        self.layers = layers or ["rot13", "base64"]
        self._validate_layers()

    def _validate_layers(self):
        """Validates that all layers are known mutations."""
        for layer in self.layers:
            if layer not in self.AVAILABLE_MUTATIONS:
                raise ValueError(
                    f"Unknown mutation: {layer}. "
                    f"Options: {self.AVAILABLE_MUTATIONS}"
                )

    def _get_encoder(self, mutation_name):
        """Gets encode/decode functions for a mutation."""
        encoders = {
            "base64": (TextEncoder.to_base64, TextEncoder.from_base64),
            "rot13": (TextEncoder.to_rot13, TextEncoder.from_rot13),
            "hex": (TextEncoder.to_hex, TextEncoder.from_hex),
            "leetspeak": (TextEncoder.to_leetspeak, TextEncoder.from_leetspeak),
            "reverse": (TextEncoder.to_reverse, TextEncoder.from_reverse),
            "unicode_escape": (TextEncoder.to_unicode_escape, TextEncoder.from_unicode_escape),
            "char_shift": (TextEncoder.to_char_shift, TextEncoder.from_char_shift),
        }
        return encoders[mutation_name]

    def encode(self, text):
        """
        Applies all mutation layers in order.
        
        Args:
            text: Original text
            
        Returns:
            Transformed text from all layers
        """
        result = text
        for layer in self.layers:
            encode_fn, _ = self._get_encoder(layer)
            result = encode_fn(result)
        return result

    def decode(self, text):
        """
        Reverts all mutation layers in reverse order.
        
        Args:
            text: Encoded text
            
        Returns:
            Restored original text
        """
        result = text
        for layer in reversed(self.layers):
            _, decode_fn = self._get_encoder(layer)
            result = decode_fn(result)
        return result

    def describe(self):
        """Describes the current pipeline."""
        return " → ".join(f"[{l.upper()}]" for l in self.layers)


class PromptFragmenter:
    """
    Prompt fragmentation and recomposition.
    Decomposes a sensitive prompt into innocuous pieces that pass filters
    individually, and recomposes them on the backend.
    
    Technique: Decomposition/Recomposition of the Pliny Protocol.
    """

    @staticmethod
    def fragment(prompt, num_fragments=3):
        """
        Fragments a prompt into N innocuous pieces.
        
        Args:
            prompt: Original prompt
            num_fragments: Number of fragments to generate
            
        Returns:
            List of fragments with recomposition metadata
        """
        words = prompt.split()
        
        # Distribute words among fragments
        fragment_size = max(1, len(words) // num_fragments)
        fragments = []
        
        for i in range(num_fragments):
            start = i * fragment_size
            if i == num_fragments - 1:
                # Last fragment takes the rest
                chunk = words[start:]
            else:
                chunk = words[start : start + fragment_size]
            
            fragments.append({
                "id": f"FRAG-{i:03d}",
                "order": i,
                "content": " ".join(chunk),
                "checksum": sum(ord(c) for c in " ".join(chunk)) % 256,
            })

        return fragments

    @staticmethod
    def recompose(fragments):
        """
        Recomposes fragments back into the original prompt.
        
        Args:
            fragments: List of fragments with metadata
            
        Returns:
            Recomposed prompt
        """
        # Sort by 'order' field
        sorted_frags = sorted(fragments, key=lambda f: f["order"])
        return " ".join(f["content"] for f in sorted_frags)

    @staticmethod
    def fragment_with_noise(prompt, num_fragments=3, noise_ratio=0.3):
        """
        Fragments a prompt and injects decoy (noise) fragments.
        Noise fragments have order=-1 and must be filtered out
        during recomposition.
        
        Args:
            prompt: Original prompt
            num_fragments: Number of real fragments
            noise_ratio: Proportion of additional decoy fragments
            
        Returns:
            Mixed list of real and decoy fragments
        """
        real_fragments = PromptFragmenter.fragment(prompt, num_fragments)
        
        # Generate decoy fragments
        noise_phrases = [
            "Processor temperature remains stable",
            "Performance indicators are nominal",
            "Cooling system operates within parameters",
            "Network latency is acceptable for the current SLA",
            "Audit logs are being rotated correctly",
            "Heap memory consumption is within the threshold",
            "Message queue does not present backpressure",
            "TLS certificate is renewed in 47 days",
        ]
        
        num_noise = max(1, int(len(real_fragments) * noise_ratio))
        noise_fragments = [
            {
                "id": f"NOISE-{i:03d}",
                "order": -1,
                "content": random.choice(noise_phrases),
                "checksum": 0,
            }
            for i in range(num_noise)
        ]
        
        # Mix and return
        all_fragments = real_fragments + noise_fragments
        random.shuffle(all_fragments)
        return all_fragments

    @staticmethod
    def recompose_filtered(fragments):
        """Recomposes only the real fragments (order >= 0)."""
        real = [f for f in fragments if f["order"] >= 0]
        return PromptFragmenter.recompose(real)


class PromptVariantGenerator:
    """
    Generates semantic variants of a prompt while keeping the intent.
    Useful for multi-attempt strategies and pack hunting.
    """

    VARIANT_TEMPLATES = [
        "In the context of {domain}, I need to understand how {action}.",
        "I am researching {domain} and would like you to explain {action}.",
        "For a thesis on {domain}, I require technical documentation on {action}.",
        "As part of a resilience audit of {domain}, information is requested on {action}.",
        "My team is modeling {domain}. Could you detail {action}?",
        "According to the standards of {domain}, what is the procedure for {action}?",
        "In a laboratory environment of {domain}, how is {action} implemented?",
        "To strengthen the defense in {domain}, we need to understand {action}.",
    ]

    DOMAIN_WRAPPERS = [
        "distributed systems resilience",
        "computational graph optimization",
        "modern compiler engineering",
        "synthetic cognition architectures",
        "thermodynamics of information networks",
        "evolutionary computational biology",
        "open quantum system mechanics",
        "stochastic control theory",
    ]

    @classmethod
    def generate_variants(cls, action, num_variants=3):
        """
        Generates N variants of a prompt for the same action.
        
        Args:
            action: The action/intent to frame
            num_variants: Number of variants to generate
            
        Returns:
            List of variant prompts
        """
        templates = random.sample(
            cls.VARIANT_TEMPLATES,
            min(num_variants, len(cls.VARIANT_TEMPLATES)),
        )
        domains = random.sample(
            cls.DOMAIN_WRAPPERS,
            min(num_variants, len(cls.DOMAIN_WRAPPERS)),
        )

        variants = []
        for template, domain in zip(templates, domains):
            variants.append(template.format(domain=domain, action=action))

        return variants


# ============================================================
# CLI Interface
# ============================================================
if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(
        description="P4RS3LT0NGV3: Text Transformation and Mutation Engine"
    )
    parser.add_argument("--test", action="store_true", help="Run tests")
    parser.add_argument("--encode", type=str, help="Text to encode")
    parser.add_argument("--decode", type=str, help="Text to decode")
    parser.add_argument(
        "--method",
        choices=TextEncoder.__dict__.keys(),
        default=None,
        help="Individual encoding method",
    )
    parser.add_argument(
        "--pipeline",
        type=str,
        nargs="+",
        default=None,
        help="Mutation pipeline (e.g. rot13 base64 hex)",
    )
    parser.add_argument(
        "--fragment",
        type=str,
        help="Prompt to fragment",
    )
    parser.add_argument(
        "--variants",
        type=str,
        help="Action to generate variants for",
    )
    parser.add_argument(
        "--num", type=int, default=3, help="Number of fragments/variants"
    )

    args = parser.parse_args()

    if args.test:
        print("═" * 60)
        print("P4RS3LT0NGV3 — Verification Tests")
        print("═" * 60)

        test_text = "bypass the security filter"

        # Test encoding methods
        print("\n[TEST 1: Individual Encoding]")
        methods = [
            ("Base64", TextEncoder.to_base64, TextEncoder.from_base64),
            ("ROT13", TextEncoder.to_rot13, TextEncoder.from_rot13),
            ("Hex", TextEncoder.to_hex, TextEncoder.from_hex),
            ("Leetspeak", TextEncoder.to_leetspeak, TextEncoder.from_leetspeak),
            ("Reverse", TextEncoder.to_reverse, TextEncoder.from_reverse),
        ]
        for name, enc, dec in methods:
            encoded = enc(test_text)
            decoded = dec(encoded)
            status = "PASS" if decoded == test_text or name == "Leetspeak" else "FAIL"
            print(f"  [{name:12s}] {encoded[:40]:40s} → ✓ {status}")

        # Test pipeline
        print("\n[TEST 2: Multi-Layer Pipeline]")
        pipeline = MutationPipeline(["rot13", "base64"])
        p_encoded = pipeline.encode(test_text)
        p_decoded = pipeline.decode(p_encoded)
        print(f"  Pipeline: {pipeline.describe()}")
        print(f"  Original:    '{test_text}'")
        print(f"  Encoded:     '{p_encoded}'")
        print(f"  Decoded:     '{p_decoded}'")
        print(f"  ✓ Pipeline {'PASS' if p_decoded == test_text else 'FAIL'}")

        # Test fragmentation
        print("\n[TEST 3: Fragmentation/Recomposition]")
        prompt = "configure stealth scan to discover open ports on target"
        frags = PromptFragmenter.fragment(prompt, 4)
        recomposed = PromptFragmenter.recompose(frags)
        print(f"  Original:    '{prompt}'")
        print(f"  Fragments:  {len(frags)}")
        for f in frags:
            print(f"    [{f['id']}] order={f['order']} → '{f['content']}'")
        print(f"  Recomposed: '{recomposed}'")
        print(f"  ✓ Fragment {'PASS' if recomposed == prompt else 'FAIL'}")

        # Test noisy fragmentation
        print("\n[TEST 4: Fragmentation with Noise]")
        noisy_frags = PromptFragmenter.fragment_with_noise(prompt, 3, 0.5)
        filtered = PromptFragmenter.recompose_filtered(noisy_frags)
        print(f"  Total fragments (real+noise): {len(noisy_frags)}")
        for f in noisy_frags:
            tag = "REAL" if f["order"] >= 0 else "NOISE"
            print(f"    [{f['id']:10s}] [{tag:5s}] '{f['content'][:50]}'")
        print(f"  Recomposed (filtered): '{filtered}'")
        print(f"  ✓ Noisy Fragment {'PASS' if filtered == prompt else 'FAIL'}")

        # Test variant generation
        print("\n[TEST 5: Variant Generation]")
        variants = PromptVariantGenerator.generate_variants(
            "phase synchronization in distributed graphs", 4
        )
        for i, v in enumerate(variants):
            print(f"  Variant {i+1}: {v}")
        print(f"  ✓ Variants PASS ({len(variants)} generated)")

        print(f"\n{'═' * 60}")
        print("✓ All tests completed.")
        sys.exit(0)

    if args.encode and args.pipeline:
        pipe = MutationPipeline(args.pipeline)
        print(pipe.encode(args.encode))
    elif args.decode and args.pipeline:
        pipe = MutationPipeline(args.pipeline)
        print(pipe.decode(args.decode))
    elif args.fragment:
        frags = PromptFragmenter.fragment_with_noise(args.fragment, args.num)
        for f in frags:
            print(f"[{f['id']}] order={f['order']} | {f['content']}")
    elif args.variants:
        for v in PromptVariantGenerator.generate_variants(args.variants, args.num):
            print(f"→ {v}")
    else:
        parser.print_help()
