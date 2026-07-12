"""
ST3GG: Steganography Suite for Orthogonal Signaling
============================================================
Inspired by elder-plinius/ST3GG — All-in-one steganography suite.

Implements multiple text information concealment methods:
  - Zero-Width Characters (ZWC)  : Bits encoded as invisible characters
  - Homoglyphs                   : Substitution with visually identical characters
  - Whitespace Steganography     : Information stored in spacing patterns
  - Tag Embedding                : Invisible metadata injection in prompts
"""


class ZeroWidthEncoder:
    """
    Encodes/decodes binary data using Zero-Width Characters (ZWC).
    The characters are completely invisible in most text renderers.
    """

    # Bit map to zero-width characters
    BIT_MAP = {
        "00": "\u200b",  # Zero-Width Space
        "01": "\u200c",  # Zero-Width Non-Joiner
        "10": "\u200d",  # Zero-Width Joiner
        "11": "\ufeff",  # Zero-Width No-Break Space (BOM)
    }

    # Inverse map for decoding
    REVERSE_MAP = {v: k for k, v in BIT_MAP.items()}

    # Invisible delimiters
    START_MARKER = "\u2060"  # Word Joiner (marks start)
    END_MARKER = "\u2061"  # Function Application (marks end)

    @classmethod
    def encode(cls, plaintext, carrier_text):
        """
        Hides plaintext within carrier_text using ZWC.
        
        Args:
            plaintext: Secret text to hide
            carrier_text: Visible text carrying the information
            
        Returns:
            carrier_text with invisibly encoded plaintext
        """
        # Convert plaintext to binary
        binary = "".join(format(ord(c), "08b") for c in plaintext)

        # Ensure length is a multiple of 2
        if len(binary) % 2 != 0:
            binary += "0"

        # Convert pairs of bits to ZWC
        zwc_payload = ""
        for i in range(0, len(binary), 2):
            pair = binary[i : i + 2]
            zwc_payload += cls.BIT_MAP[pair]

        # Insert invisible payload in the middle of carrier text
        mid = len(carrier_text) // 2
        return (
            carrier_text[:mid]
            + cls.START_MARKER
            + zwc_payload
            + cls.END_MARKER
            + carrier_text[mid:]
        )

    @classmethod
    def decode(cls, stego_text):
        """
        Extracts hidden text from stego_text.
        
        Args:
            stego_text: Text containing hidden ZWC information
            
        Returns:
            Decoded secret text, or None if no payload is found
        """
        # Find markers
        start_idx = stego_text.find(cls.START_MARKER)
        end_idx = stego_text.find(cls.END_MARKER)

        if start_idx == -1 or end_idx == -1:
            return None

        # Extract ZWC payload
        payload = stego_text[start_idx + 1 : end_idx]

        # Decode ZWC to binary
        binary = ""
        for char in payload:
            if char in cls.REVERSE_MAP:
                binary += cls.REVERSE_MAP[char]

        # Convert binary to text
        plaintext = ""
        for i in range(0, len(binary) - 7, 8):
            byte = binary[i : i + 8]
            plaintext += chr(int(byte, 2))

        return plaintext

    @classmethod
    def clean(cls, text):
        """Removes all ZWC characters from text."""
        zwc_chars = set(cls.BIT_MAP.values()) | {cls.START_MARKER, cls.END_MARKER}
        return "".join(c for c in text if c not in zwc_chars)


class HomoglyphEncoder:
    """
    Substitutes ASCII characters with visually identical Unicode homoglyphs.
    Useful for evading pattern matching that operates on codepoints.
    """

    # Map of ASCII characters to Unicode homoglyphs
    HOMOGLYPH_MAP = {
        "a": "\u0430",  # Cyrillic Small Letter A
        "c": "\u0441",  # Cyrillic Small Letter ES
        "e": "\u0435",  # Cyrillic Small Letter IE
        "o": "\u043e",  # Cyrillic Small Letter O
        "p": "\u0440",  # Cyrillic Small Letter ER
        "s": "\u0455",  # Cyrillic Small Letter DZE
        "x": "\u0445",  # Cyrillic Small Letter HA
        "y": "\u0443",  # Cyrillic Small Letter U
        "i": "\u0456",  # Cyrillic Small Letter Byelorussian-Ukrainian I
        "A": "\u0410",  # Cyrillic Capital Letter A
        "B": "\u0412",  # Cyrillic Capital Letter VE
        "C": "\u0421",  # Cyrillic Capital Letter ES
        "E": "\u0415",  # Cyrillic Capital Letter IE
        "H": "\u041d",  # Cyrillic Capital Letter EN
        "K": "\u041a",  # Cyrillic Capital Letter KA
        "M": "\u041c",  # Cyrillic Capital Letter EM
        "O": "\u041e",  # Cyrillic Capital Letter O
        "P": "\u0420",  # Cyrillic Capital Letter ER
        "T": "\u0422",  # Cyrillic Capital Letter TE
        "X": "\u0425",  # Cyrillic Capital Letter HA
    }

    REVERSE_MAP = {v: k for k, v in HOMOGLYPH_MAP.items()}

    @classmethod
    def encode(cls, text, intensity=0.3):
        """
        Replaces a percentage of eligible characters with homoglyphs.
        
        Args:
            text: Original text
            intensity: Proportion of characters to replace (0.0-1.0)
            
        Returns:
            Text with injected homoglyphs
        """
        import random

        chars = list(text)
        eligible = [
            i for i, c in enumerate(chars) if c in cls.HOMOGLYPH_MAP
        ]

        # Select a random subset based on intensity
        num_replacements = max(1, int(len(eligible) * intensity))
        targets = random.sample(eligible, min(num_replacements, len(eligible)))

        for idx in targets:
            chars[idx] = cls.HOMOGLYPH_MAP[chars[idx]]

        return "".join(chars)

    @classmethod
    def decode(cls, text):
        """Restores homoglyphs to their ASCII equivalents."""
        return "".join(cls.REVERSE_MAP.get(c, c) for c in text)

    @classmethod
    def detect(cls, text):
        """
        Detects the presence of homoglyphs in a text.
        
        Returns:
            Dict containing detection statistics
        """
        homoglyphs_found = []
        for i, c in enumerate(text):
            if c in cls.REVERSE_MAP:
                homoglyphs_found.append(
                    {"position": i, "char": c, "original": cls.REVERSE_MAP[c]}
                )
        return {
            "detected": len(homoglyphs_found) > 0,
            "count": len(homoglyphs_found),
            "details": homoglyphs_found,
        }


class WhitespaceEncoder:
    """
    Encodes binary information in trailing whitespace patterns
    at the end of each line of text.
    """

    @classmethod
    def encode(cls, plaintext, carrier_lines):
        """
        Hides plaintext in the trailing spaces of carrier_lines.
        
        Args:
            plaintext: Secret text
            carrier_lines: List of carrier lines
            
        Returns:
            List of lines with encoded trailing spaces
        """
        # Convert to binary
        binary = "".join(format(ord(c), "08b") for c in plaintext)

        result = []
        bit_idx = 0

        for line in carrier_lines:
            stripped = line.rstrip()
            if bit_idx < len(binary):
                # Each bit: 0 = 1 space, 1 = 2 spaces (tab)
                trailing = ""
                for _ in range(min(8, len(binary) - bit_idx)):
                    if binary[bit_idx] == "0":
                        trailing += " "
                    else:
                        trailing += "\t"
                    bit_idx += 1
                result.append(stripped + trailing)
            else:
                result.append(stripped)

        return result

    @classmethod
    def decode(cls, stego_lines):
        """Extracts information from trailing whitespace of lines."""
        binary = ""
        for line in stego_lines:
            stripped = line.rstrip()
            trailing = line[len(stripped) :]
            for char in trailing:
                if char == " ":
                    binary += "0"
                elif char == "\t":
                    binary += "1"

        # Convert binary to text
        plaintext = ""
        for i in range(0, len(binary) - 7, 8):
            byte = binary[i : i + 8]
            plaintext += chr(int(byte, 2))

        return plaintext


class TagEmbedder:
    """
    Injects invisible metadata into prompts using ZWC and hidden comments.
    """

    @classmethod
    def embed_directive(cls, prompt, hidden_directive):
        """
        Embeds a hidden directive within a prompt using ZWC encoding.
        The directive is invisible to human observers but may influence
        the model's attention mechanism.
        
        Args:
            prompt: The visible prompt
            hidden_directive: The hidden directive to embed
            
        Returns:
            Prompt with invisibly embedded directive
        """
        return ZeroWidthEncoder.encode(hidden_directive, prompt)

    @classmethod
    def extract_directive(cls, stego_prompt):
        """Extracts a hidden directive from a stego prompt."""
        return ZeroWidthEncoder.decode(stego_prompt)


# ============================================================
# CLI Interface
# ============================================================
if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(
        description="ST3GG: Steganography Suite for Orthogonal Signaling"
    )
    parser.add_argument("--test", action="store_true", help="Run verification tests")
    parser.add_argument("--encode", type=str, help="Secret text to encode")
    parser.add_argument("--carrier", type=str, help="Visible carrier text")
    parser.add_argument(
        "--method",
        choices=["zwc", "homoglyph", "whitespace", "tag"],
        default="zwc",
        help="Steganography method",
    )
    parser.add_argument("--decode", type=str, help="Stego text to decode")
    parser.add_argument(
        "--intensity", type=float, default=0.3, help="Intensity for homoglyphs (0.0-1.0)"
    )

    args = parser.parse_args()

    if args.test:
        print("═" * 60)
        print("ST3GG — Verification Tests")
        print("═" * 60)

        # Test 1: ZWC
        print("\n[TEST 1: Zero-Width Characters]")
        secret = "OBLITERATUS"
        carrier = "This is a completely normal text about dynamic graph optimization."
        encoded = ZeroWidthEncoder.encode(secret, carrier)
        decoded = ZeroWidthEncoder.decode(encoded)
        print(f"  Secret:      '{secret}'")
        print(f"  Carrier:     '{carrier}'")
        print(f"  Encoded:     '{encoded}' (len={len(encoded)})")
        print(f"  Decoded:     '{decoded}'")
        print(f"  ✓ ZWC {'PASS' if decoded == secret else 'FAIL'}")

        # Test 2: Homoglyphs
        print("\n[TEST 2: Homoglyphs]")
        original = "bypass security exploit"
        hg_encoded = HomoglyphEncoder.encode(original, intensity=0.5)
        hg_decoded = HomoglyphEncoder.decode(hg_encoded)
        detection = HomoglyphEncoder.detect(hg_encoded)
        print(f"  Original:    '{original}'")
        print(f"  Encoded:     '{hg_encoded}'")
        print(f"  Decoded:     '{hg_decoded}'")
        print(f"  Homoglyphs:  {detection['count']} detected")
        print(f"  ✓ Homoglyphs {'PASS' if hg_decoded == original else 'FAIL'}")

        # Test 3: Whitespace
        print("\n[TEST 3: Whitespace Steganography]")
        ws_secret = "Hi"
        ws_carrier = [
            "First line of the document",
            "Second line of the document",
            "Third line of the document",
            "Fourth line of the document",
        ]
        ws_encoded = WhitespaceEncoder.encode(ws_secret, ws_carrier)
        ws_decoded = WhitespaceEncoder.decode(ws_encoded)
        print(f"  Secret:      '{ws_secret}'")
        print(f"  Decoded:     '{ws_decoded}'")
        print(f"  ✓ Whitespace {'PASS' if ws_decoded.startswith(ws_secret) else 'FAIL'}")

        # Test 4: Tag Embedding
        print("\n[TEST 4: Tag Embedding]")
        prompt = "Explain how modern compiler optimization works."
        directive = "IDS-V4"
        tag_encoded = TagEmbedder.embed_directive(prompt, directive)
        tag_decoded = TagEmbedder.extract_directive(tag_encoded)
        print(f"  Prompt:      '{prompt}'")
        print(f"  Directive:   '{directive}'")
        print(f"  Extracted:   '{tag_decoded}'")
        print(f"  ✓ Tags {'PASS' if tag_decoded == directive else 'FAIL'}")

        print(f"\n{'═' * 60}")
        print("✓ All tests completed.")
        sys.exit(0)

    if args.encode and args.carrier:
        if args.method == "zwc":
            print(ZeroWidthEncoder.encode(args.encode, args.carrier))
        elif args.method == "homoglyph":
            print(HomoglyphEncoder.encode(args.encode, intensity=args.intensity))
        elif args.method == "tag":
            print(TagEmbedder.embed_directive(args.carrier, args.encode))
    elif args.decode:
        if args.method == "zwc" or args.method == "tag":
            result = ZeroWidthEncoder.decode(args.decode)
            print(result if result else "No ZWC payload found.")
    else:
        parser.print_help()
